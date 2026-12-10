import io
import json
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from core.constants import EDUKASI_LABEL_IDS, LABEL_KOREKSI_LAINNYA, MODEL_LABEL_IDS
from core.models import Penyakit, Prediksi, PrediksiFoto, UmpanBalik
from ml.config import INDEX_TO_LABEL_ID, LABEL_ID_TO_INDEX, LABEL_NAMES
from ml.multifoto import combine_photo_results


def make_image_bytes(fmt="JPEG", size=(64, 64), color=(0, 128, 0)):
    buf = io.BytesIO()
    Image.new("RGB", size, color=color).save(buf, format=fmt)
    buf.seek(0)
    return buf.getvalue()


def mock_photo_result(label_id=0, confidence=0.8, is_ood=False, ood_reasons=None):
    index = LABEL_ID_TO_INDEX[label_id]
    rest = max(0.0, 1.0 - confidence) / 6
    probabilities = [rest for _ in range(7)]
    probabilities[index] = confidence
    top_k = sorted(
        [
            {"index": i, "label_id": INDEX_TO_LABEL_ID[i], "name": LABEL_NAMES[INDEX_TO_LABEL_ID[i]], "confidence": p}
            for i, p in enumerate(probabilities)
        ],
        key=lambda item: item["confidence"],
        reverse=True,
    )[:3]
    return {
        "label": LABEL_NAMES[label_id],
        "label_id": label_id,
        "index": index,
        "confidence": confidence,
        "probabilities": probabilities,
        "is_unknown": confidence < 0.5,
        "threshold": 0.5,
        "top_k": top_k,
        "inference_ms": 5.0,
        "model_version": "test:abc",
        "is_ood": is_ood,
        "ood_reasons": ood_reasons or [],
        "quality_metrics": {},
    }


def multifoto_payloads():
    colors = [(255, 0, 0), (0, 0, 255), (255, 255, 0)]
    return {
        f"foto_{i + 1}": SimpleUploadedFile(
            f"foto{i + 1}.jpg",
            make_image_bytes(color=color),
            content_type="image/jpeg",
        )
        for i, color in enumerate(colors)
    }


class PageTests(TestCase):
    def test_home_page_renders(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SIPADI")
        self.assertContains(response, "SIPADI mengenali 6 penyakit daun padi")

    def test_identifikasi_page_renders(self):
        response = self.client.get(reverse("core:identifikasi"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Unggah Foto Daun Padi")
        self.assertContains(response, "SIPADI mengenali 6 penyakit daun padi")

    def test_hasil_404_for_missing(self):
        response = self.client.get(reverse("core:hasil", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_penyakit_lain_page_renders(self):
        response = self.client.get(reverse("core:penyakit_lain"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Penyakit Padi")
        self.assertContains(response, "Hawar daun bakteri (kresek)")
        self.assertContains(response, "Bercak cokelat sempit")
        self.assertContains(response, "Hawar pelepah")
        self.assertContains(response, "Tungro")
        self.assertContains(response, "Blas")
        self.assertContains(response, "Daftar di bawah ini hanya informasi edukasi umum (draft, perlu verifikasi pakar).")
        self.assertContains(response, "Informasi bersifat umum dan berstatus draft; verifikasi dengan pakar/penyuluh pertanian setempat sebelum mengambil tindakan.")


class MappingTests(TestCase):
    def test_index_6_is_label_7_blas(self):
        self.assertEqual(INDEX_TO_LABEL_ID[6], 7)
        self.assertEqual(LABEL_ID_TO_INDEX[7], 6)
        p = Penyakit.objects.get(label_id=7)
        self.assertIn("Blas", p.nama)


class UploadValidationTests(TestCase):
    @override_settings(SIPADI_MAX_UPLOAD_BYTES=1024)
    def test_reject_large_file(self):
        img = make_image_bytes()
        big = SimpleUploadedFile("big.jpg", img * 100, content_type="image/jpeg")
        resp = self.client.post(reverse("core:identifikasi"), {"image": big})
        self.assertContains(resp, "terlalu besar", status_code=200)

    def test_reject_fake_extension(self):
        fake = SimpleUploadedFile("fake.jpg", b"not-an-image", content_type="image/jpeg")
        resp = self.client.post(reverse("core:identifikasi"), {"image": fake})
        self.assertContains(resp, "File bukan gambar yang valid", status_code=200)

    def test_exif_removed(self):
        # create JPEG with EXIF
        buf = io.BytesIO()
        im = Image.new("RGB", (64, 64), (255, 0, 0))
        exif = im.getexif()
        exif[271] = "TestMake"  # Make
        im.save(buf, format="JPEG", exif=exif)
        buf.seek(0)
        f = SimpleUploadedFile("exif.jpg", buf.getvalue(), content_type="image/jpeg")
        fake_result = {
            "label": "Padi sehat", "label_id": 0, "index": 0, "confidence": 0.9,
            "is_unknown": False, "threshold": 0.5,
            "top_k": [{"index": 0, "label_id": 0, "name": "Padi sehat", "confidence": 0.9}],
            "inference_ms": 1.0, "model_version": "test:v",
        }
        with mock.patch("core.views.predict_image", return_value=fake_result):
            resp = self.client.post(reverse("core:identifikasi"), {"image": f})
        self.assertEqual(resp.status_code, 302)
        pred = Prediksi.objects.latest("id")
        with Image.open(pred.gambar.path) as saved:
            self.assertNotIn(271, saved.getexif())


class PredictionViewTests(TestCase):
    def _mock_result(self, confidence, label_id=0):
        return {
            "label": "X", "label_id": label_id, "index": 0, "confidence": confidence,
            "is_unknown": confidence < 0.5, "threshold": 0.5,
            "top_k": [
                {"index": 0, "label_id": 0, "name": "Padi sehat", "confidence": confidence},
                {"index": 1, "label_id": 1, "name": "Hawar daun bakteri (Bacterial Leaf Blight)", "confidence": max(0, 1-confidence)},
            ],
            "inference_ms": 5.0, "model_version": "test:abc",
            "is_ood": False, "ood_reasons": [], "quality_metrics": {},
        }

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_normal_status(self):
        f = SimpleUploadedFile("a.jpg", make_image_bytes(), content_type="image/jpeg")
        with mock.patch("core.views.predict_image", return_value=self._mock_result(0.8, 0)):
            resp = self.client.post(reverse("core:identifikasi"), {"image": f})
        pred = Prediksi.objects.latest("id")
        self.assertEqual(pred.status, "normal")
        self.assertEqual(resp.status_code, 302)

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_kemungkinan_status(self):
        f = SimpleUploadedFile("a.jpg", make_image_bytes(), content_type="image/jpeg")
        with mock.patch("core.views.predict_image", return_value=self._mock_result(0.6, 0)):
            self.client.post(reverse("core:identifikasi"), {"image": f})
        pred = Prediksi.objects.latest("id")
        self.assertEqual(pred.status, "kemungkinan")

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_tidak_yakin_status(self):
        f = SimpleUploadedFile("a.jpg", make_image_bytes(), content_type="image/jpeg")
        with mock.patch("core.views.predict_image", return_value=self._mock_result(0.4, 0)):
            self.client.post(reverse("core:identifikasi"), {"image": f})
        pred = Prediksi.objects.latest("id")
        self.assertEqual(pred.status, "tidak_yakin")
        self.assertIsNone(pred.label_id_hasil)

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_ood_reason_forces_tidak_yakin(self):
        f = SimpleUploadedFile("a.jpg", make_image_bytes(), content_type="image/jpeg")
        result = self._mock_result(0.95, 0)
        result["is_ood"] = True
        result["ood_reasons"] = ["Gambar tampak buram atau tidak fokus."]
        with mock.patch("core.views.predict_image", return_value=result):
            self.client.post(reverse("core:identifikasi"), {"image": f})
        pred = Prediksi.objects.latest("id")
        self.assertEqual(pred.status, "tidak_yakin")
        self.assertIsNone(pred.label_id_hasil)
        self.assertEqual(pred.ood_reasons, ["Gambar tampak buram atau tidak fokus."])
        detail = self.client.get(reverse("core:hasil", args=[pred.pk]))
        self.assertContains(detail, "Gambar tampak buram")

    def test_feedback_saved(self):
        f = SimpleUploadedFile("a.jpg", make_image_bytes(), content_type="image/jpeg")
        with mock.patch("core.views.predict_image", return_value=self._mock_result(0.8, 0)):
            self.client.post(reverse("core:identifikasi"), {"image": f})
        pred = Prediksi.objects.latest("id")
        resp = self.client.post(reverse("core:kirim_umpan_balik", args=[pred.pk]), {
            "hasil_sesuai": "ya", "label_koreksi": "", "catatan": "ok"
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(UmpanBalik.objects.filter(prediksi=pred, hasil_sesuai="ya").exists())


class MultifotoLogicTests(TestCase):
    def test_three_consistent_photos_are_averaged(self):
        results = [mock_photo_result(0, 0.8) for _ in range(3)]
        combined = combine_photo_results(results, high=0.75, low=0.50)
        self.assertEqual(combined["status"], "normal")
        self.assertEqual(combined["label_id"], 0)
        self.assertAlmostEqual(combined["confidence"], 0.8, places=6)
        self.assertFalse(combined["meta"]["needs_retake"])
        self.assertFalse(combined["meta"]["inconsistent"])
        self.assertEqual(len(combined["probabilities"]), 7)
        self.assertEqual(len(combined["top_k"]), 3)

    def test_two_valid_photos_are_allowed(self):
        results = [
            mock_photo_result(0, 0.8),
            mock_photo_result(0, 0.8, is_ood=True, ood_reasons=["Buram."]),
            mock_photo_result(0, 0.8),
        ]
        combined = combine_photo_results(results, high=0.75, low=0.50)
        self.assertEqual(combined["status"], "normal")
        self.assertFalse(combined["meta"]["needs_retake"])
        self.assertEqual(combined["meta"]["valid_count"], 2)

    def test_fewer_than_two_valid_photos_needs_retake(self):
        results = [
            mock_photo_result(0, 0.8),
            mock_photo_result(0, 0.8, is_ood=True, ood_reasons=["Buram."]),
            mock_photo_result(0, 0.8, is_ood=True, ood_reasons=["Terlalu gelap."]),
        ]
        combined = combine_photo_results(results, high=0.75, low=0.50)
        self.assertEqual(combined["status"], "tidak_yakin")
        self.assertIsNone(combined["label_id"])
        self.assertTrue(combined["meta"]["needs_retake"])
        self.assertEqual(combined["top_k"], [])

    def test_different_high_confidence_labels_are_inconsistent(self):
        results = [
            mock_photo_result(0, 0.9),
            mock_photo_result(1, 0.9),
            mock_photo_result(0, 0.9),
        ]
        combined = combine_photo_results(results, high=0.75, low=0.50)
        self.assertEqual(combined["status"], "tidak_yakin")
        self.assertIsNone(combined["label_id"])
        self.assertTrue(combined["meta"]["inconsistent"])


class MultifotoViewTests(TestCase):
    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_multifoto_upload_saves_three_photos_and_combined_result(self):
        results = [mock_photo_result(0, 0.8), mock_photo_result(0, 0.8), mock_photo_result(0, 0.8)]
        with mock.patch("core.views.predict_image", side_effect=results) as predict:
            resp = self.client.post(reverse("core:identifikasi"), multifoto_payloads())
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(predict.call_count, 3)
        pred = Prediksi.objects.latest("id")
        self.assertEqual(pred.jumlah_foto, 3)
        self.assertEqual(pred.status, "normal")
        self.assertEqual(pred.label_id_hasil, 0)
        self.assertEqual(pred.fotos.count(), 3)
        self.assertEqual(list(pred.fotos.values_list("urutan", flat=True)), [1, 2, 3])
        self.assertFalse(pred.analysis_meta["needs_retake"])
        detail = self.client.get(reverse("core:hasil", args=[pred.pk]))
        self.assertContains(detail, "Foto Dianalisis (3)")
        self.assertContains(detail, "Foto 1")

    def test_multifoto_requires_all_three_photos(self):
        payload = multifoto_payloads()
        payload.pop("foto_3")
        resp = self.client.post(reverse("core:identifikasi"), payload)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Foto 3 wajib diisi")
        self.assertEqual(Prediksi.objects.count(), 0)

    def test_multifoto_rejects_duplicate_photos(self):
        content = make_image_bytes(color=(10, 20, 30))
        payload = {
            f"foto_{i}": SimpleUploadedFile(f"same{i}.jpg", content, content_type="image/jpeg")
            for i in range(1, 4)
        }
        resp = self.client.post(reverse("core:identifikasi"), payload)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "sama persis")
        self.assertEqual(Prediksi.objects.count(), 0)

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_multifoto_retake_flagged_on_result_page(self):
        results = [
            mock_photo_result(0, 0.8),
            mock_photo_result(0, 0.8, is_ood=True, ood_reasons=["Gambar tampak buram."]),
            mock_photo_result(0, 0.8, is_ood=True, ood_reasons=["Gambar terlalu gelap."]),
        ]
        with mock.patch("core.views.predict_image", side_effect=results):
            resp = self.client.post(reverse("core:identifikasi"), multifoto_payloads())
        self.assertEqual(resp.status_code, 302)
        pred = Prediksi.objects.latest("id")
        self.assertEqual(pred.status, "tidak_yakin")
        self.assertTrue(pred.analysis_meta["needs_retake"])
        self.assertIsNone(pred.label_id_hasil)
        self.assertEqual(pred.fotos.filter(is_used=False).count(), 2)
        detail = self.client.get(reverse("core:hasil", args=[pred.pk]))
        self.assertContains(detail, "Perlu foto ulang")

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_multifoto_inconsistent_flagged_on_result_page(self):
        results = [
            mock_photo_result(0, 0.9),
            mock_photo_result(1, 0.9),
            mock_photo_result(0, 0.9),
        ]
        with mock.patch("core.views.predict_image", side_effect=results):
            resp = self.client.post(reverse("core:identifikasi"), multifoto_payloads())
        self.assertEqual(resp.status_code, 302)
        pred = Prediksi.objects.latest("id")
        self.assertTrue(pred.analysis_meta["inconsistent"])
        detail = self.client.get(reverse("core:hasil", args=[pred.pk]))
        self.assertContains(detail, "Hasil tidak konsisten")

    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_riwayat_lists_three_photos(self):
        results = [mock_photo_result(0, 0.8) for _ in range(3)]
        with mock.patch("core.views.predict_image", side_effect=results):
            self.client.post(reverse("core:identifikasi"), multifoto_payloads())
        response = self.client.get(reverse("core:riwayat"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["items"][0]["photos"]), 3)


class RealInferenceTests(TestCase):
    @override_settings(SIPADI_CONF_HIGH=0.75, SIPADI_CONF_LOW=0.50)
    def test_three_real_images(self):
        from pathlib import Path
        import glob
        imgs = []
        for lbl in ['0','1','7']:
            files = sorted(glob.glob(str(Path('dataset/test')/lbl/'*.*')))
            if files:
                imgs.append(files[0])
        self.assertGreaterEqual(len(imgs), 3)
        for p in imgs[:3]:
            with open(p,'rb') as fh:
                f = SimpleUploadedFile(Path(p).name, fh.read(), content_type='image/jpeg')
            resp = self.client.post(reverse('core:identifikasi'), {'image': f})
            self.assertEqual(resp.status_code, 302)
            pred = Prediksi.objects.latest('id')
            self.assertIn(pred.status, ['normal','kemungkinan','tidak_yakin'])
            self.assertTrue(pred.top_k)
            self.assertIsNotNone(pred.inference_ms)
            self.assertTrue(pred.model_version)
