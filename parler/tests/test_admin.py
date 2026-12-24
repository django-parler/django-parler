from django.contrib.admin import AdminSite
from django.contrib.admin.utils import label_for_field
from django.contrib.auth import get_user_model
from django.test import RequestFactory

from parler.admin import TranslatableAdmin

from .testapp.models import AbstractModel, ConcreteModel, SimpleModel
from .utils import AppTestCase


class AdminTests(AppTestCase):
    """
    Test admin features
    """

    def test_list_label(self):
        # See that adding a field to the admin list_display also receives the translated title
        # This happens by TranslatedFieldDescriptor.short_description
        self.assertEqual(label_for_field("tr_title", SimpleModel), "Translated Title")

    def test_list_label_abc(self):
        # See that the TranslatedFieldDescriptor of the concrete model properly routes to the proper model
        self.assertEqual(label_for_field("tr_title", ConcreteModel), "Translated Title")

        # See that the TranslatedFieldDescriptor of the abstract model handles the fallback properly.
        self.assertEqual(label_for_field("tr_title", AbstractModel), "Tr title")

    def test_default_change_form_template(self):
        site = AdminSite()
        site.register(SimpleModel, TranslatableAdmin)
        admin = site._registry[SimpleModel]
        self.assertEqual(admin.default_change_form_template, "admin/change_form.html")

        # Avoid str + __proxy__ errors
        self.assertEqual(
            "default/" + admin.default_change_form_template, "default/admin/change_form.html"
        )

    def test_delete_translation_includes_admin_media(self):
        from article.models import Article
        from django.contrib import admin as django_admin

        user_model = get_user_model()
        user = user_model.objects.create_superuser(
            username="admin_delete_test",
            email="admin_delete_test@example.com",
            password="password",
        )
        obj = Article.objects.language("en").create(
            title="Hello", slug="hello", content="English content"
        )
        obj.set_current_language("nl")
        obj.title = "Hallo"
        obj.slug = "hallo"
        obj.content = "Dutch content"
        obj.save()

        model_admin = django_admin.site._registry[Article]
        request = RequestFactory().get(
            f"/en/admin/article/article/{obj.pk}/delete-translation/nl/"
        )
        request.user = user

        response = model_admin.delete_translation(request, str(obj.pk), "nl")
        self.assertEqual(response.status_code, 200)
        self.assertIn("media", response.context_data)
        response.render()
        self.assertIn(b"admin/js/jquery.init.js", response.content)
        self.assertIn(b"admin/js/cancel.js", response.content)
