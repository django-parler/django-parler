.. _quickstart:

Quick start guide
=================

Installing django-parler
------------------------

The package can be installed using::

    pip install django-parler

Add the following settings::

    INSTALLED_APPS += (
        'parler',
    )


A brief overview
----------------

Creating models
~~~~~~~~~~~~~~~

Using the :class:`~parler.models.TranslatedFields` wrapper, model fields can be marked as translatable::

    from django.db import models
    from django.utils.translation import gettext_lazy as _

    from parler.models import TranslatableModel, TranslatedFields

    class MyModel(TranslatableModel):
        translations = TranslatedFields(
            title=models.CharField(_("Title"), max_length=200)
        )

        def __str__(self):
            return self.safe_translation_getter("title", any_language=True) or ""


django-parler stores ``title`` in a separate translation table with one row per object
and language. Run ``python manage.py makemigrations`` and ``python manage.py migrate``
to create both tables.

Accessing fields
~~~~~~~~~~~~~~~~

In the Django shell, import ``MyModel`` from your app and create an object
with its first translation. Specifying ``'en'`` makes this example independent
of your project's default language::

    >>> obj = MyModel.objects.language('en').create(title='cheese omelet')
    >>> obj.get_current_language()
    'en'
    >>> obj.title
    'cheese omelet'

Switching languages alone does not create a translation. Assign a title
and save the object to store the French translation::

    >>> obj.set_current_language('fr')
    >>> obj.title = 'omelette au fromage'
    >>> obj.save()

If neither the current language nor a fallback has a translation, reading
``obj.title`` raises :class:`~parler.models.TranslationDoesNotExist`.

Filtering translations
~~~~~~~~~~~~~~~~~~~~~~

To query translated fields, use the :func:`~parler.managers.TranslatableManager.translated` method::

    >>> MyModel.objects.translated('en', title='cheese omelet').exists()
    True

To include the configured fallback languages in the search, use::

    >>> matches = MyModel.objects.active_translations('en', title='cheese omelet')
    >>> matches.distinct().exists()
    True

This returns objects in the languages which are considered "active", which are:

* The current language
* The fallback languages when ``hide_untranslated=False`` in the :ref:`PARLER_LANGUAGES` setting.

.. note::

   Due to :ref:`ORM restrictions <orm-restrictions>` the query should be performed in
   a single :func:`~parler.managers.TranslatableManager.translated`
   or :func:`~parler.managers.TranslatableManager.active_translations` call.

   The :func:`~parler.managers.TranslatableManager.active_translations` method typically needs to
   include a :func:`~django.db.models.query.QuerySet.distinct` call to avoid duplicate results of the same object.


Changing the language
~~~~~~~~~~~~~~~~~~~~~

The queryset can be instructed to return objects in a specific language::

    >>> obj = MyModel.objects.language('fr').get(pk=obj.pk)
    >>> obj.title
    'omelette au fromage'

This only sets the language of the object.
By default, the current Django language is used.

Use :func:`~parler.models.TranslatableModel.get_current_language`
and :func:`~parler.models.TranslatableModel.set_current_language`
to read and change the language on individual objects.
Use the context manager to change it temporarily::

    >>> from parler.utils.context import switch_language
    >>> with switch_language(obj, 'en'):
    ...     print(obj.title)
    cheese omelet
    >>> obj.title
    'omelette au fromage'

To read a single field in a specific language::

    >>> obj.safe_translation_getter('title', language_code='en')
    'cheese omelet'


Configuration
-------------

By default, the fallback languages are the same as: ``[LANGUAGE_CODE]``.
The fallback language can be changed in the settings::

    PARLER_DEFAULT_LANGUAGE_CODE = 'en'


Optionally, the admin tabs can be configured too::

    PARLER_LANGUAGES = {
        None: (
            {'code': 'en',},
            {'code': 'en-us',},
            {'code': 'it',},
            {'code': 'nl',},
        ),
        'default': {
            'fallbacks': ['en'],          # defaults to PARLER_DEFAULT_LANGUAGE_CODE
            'hide_untranslated': False,   # the default; let .active_translations() return fallbacks too.
        }
    }

Replace ``None`` with the :setting:`SITE_ID` when you run a multi-site project with the sites framework.
Each :setting:`SITE_ID` can be added as additional entry in the dictionary.
