from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import Work


class WorkFlowTest(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.student = users.create_user("student")
        self.other = users.create_user("other")
        self.reviewer = users.create_user("reviewer", is_staff=True)
        self.work = Work.objects.create(owner=self.student, title="Проверка стенда")
        self.submit = reverse("submit", args=[self.work.pk])
        self.grade = reverse("grade", args=[self.work.pk])

    def test_allowed_transitions(self):
        self.client.force_login(self.student)
        self.assertRedirects(self.client.post(self.submit), "/")
        self.assertEqual(self.client.post(self.submit).status_code, 409)
        self.client.force_login(self.reviewer)
        self.assertRedirects(self.client.post(self.grade, {"score": "5"}), "/")
        self.assertEqual(self.client.post(self.grade, {"score": "4"}).status_code, 409)
        self.work.refresh_from_db()
        self.assertEqual((self.work.state, self.work.score), (Work.State.GRADED, 5))

    def test_roles_and_order(self):
        self.assertEqual(self.client.post(self.submit).status_code, 302)
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get("/"), self.work.title)
        self.assertEqual(self.client.post(self.submit).status_code, 409)
        self.client.force_login(self.student)
        self.assertContains(self.client.get("/"), self.work.title)
        self.assertEqual(self.client.post(self.grade, {"score": "5"}).status_code, 403)
        self.client.force_login(self.reviewer)
        self.assertEqual(self.client.post(self.grade, {"score": "5"}).status_code, 409)
        self.assertEqual(self.client.post(self.grade, {"score": "9"}).status_code, 400)
        self.assertEqual(self.client.get(self.grade).status_code, 405)

    def test_database_enforces_valid_states(self):
        for state, score in (("graded", None), ("graded", 8), ("draft", 4), ("other", None)):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Work.objects.create(owner=self.student, title="Ошибочная запись", state=state, score=score)

    def test_database_health(self):
        self.assertEqual(self.client.get(reverse("health")).content, b"ok\n")
