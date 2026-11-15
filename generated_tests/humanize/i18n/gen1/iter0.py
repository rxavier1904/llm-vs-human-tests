import os
import threading
from unittest.mock import MagicMock, patch

import pytest

import humanize.i18n as i18n


@pytest.fixture(autouse=True)
def reset_i18n_state():
    """Reset global i18n module state before and after each test."""
    original_translations = i18n._TRANSLATIONS.copy()
    i18n.deactivate()
    yield
    i18n._TRANSLATIONS = original_translations
    i18n.deactivate()


def test_gettext_noop():
    assert i18n.gettext_noop("Hello") == "Hello"
    assert i18n.gettext_noop("") == ""


def test_default_unactivated_state():
    assert i18n.gettext("Hello") == "Hello"
    assert i18n.ngettext("Apple", "Apples", 1) == "Apple"
    assert i18n.ngettext("Apple", "Apples", 2) == "Apples"
    assert i18n.pgettext("context", "Hello") == "Hello"
    assert i18n.thousands_separator() == ","


def test_thousands_separator():
    i18n._CURRENT.locale = "fr_FR"
    assert i18n.thousands_separator() == " "

    i18n._CURRENT.locale = "en_US"
    assert i18n.thousands_separator() == ","

    i18n.deactivate()
    assert i18n.thousands_separator() == ","


def test_activate_with_explicit_path():
    mock_translation = MagicMock()
    mock_translation.gettext.side_effect = lambda msg: f"translated_{msg}"

    with patch("gettext.translation", return_value=mock_translation) as mock_gettext_trans:
        res = i18n.activate("es_ES", path="/custom/path")

        assert res == mock_translation
        assert i18n._CURRENT.locale == "es_ES"
        mock_gettext_trans.assert_called_once_with("humanize", "/custom/path", ["es_ES"])
        assert i18n.gettext("Hello") == "translated_Hello"


def test_activate_caching():
    mock_translation = MagicMock()

    with patch("gettext.translation", return_value=mock_translation) as mock_gettext_trans:
        i18n.activate("es_ES", path="/custom/path")
        assert mock_gettext_trans.call_count == 1

        # Activating same locale again should use cached translation without calling translation()
        i18n.activate("es_ES", path="/custom/path")
        assert mock_gettext_trans.call_count == 1


def test_activate_default_path():
    mock_translation = MagicMock()

    with patch("gettext.translation", return_value=mock_translation):
        with patch.object(i18n, "_get_default_locale_path", return_value="/default/locale"):
            i18n.activate("de_DE")
            assert i18n._CURRENT.locale == "de_DE"


def test_activate_missing_path_raises_exception():
    with patch.object(i18n, "_get_default_locale_path", return_value=None):
        with pytest.raises(Exception, match="Humanize cannot determinate the default location"):
            i18n.activate("de_DE")


def test_deactivate():
    mock_translation = MagicMock()
    mock_translation.gettext.return_value = "Hola"

    with patch("gettext.translation", return_value=mock_translation):
        i18n.activate("es_ES", path="/path")
        assert i18n.gettext("Hello") == "Hola"

        i18n.deactivate()
        assert getattr(i18n._CURRENT, "locale", None) is None
        assert i18n.gettext("Hello") == "Hello"


def test_get_translation_fallback():
    i18n._CURRENT.locale = "unloaded_locale"
    translation = i18n.get_translation()
    assert isinstance(translation, i18n.gettext_module.NullTranslations)


def test_pgettext_fallback_implementation():
    class LegacyTranslations:
        """Emulate NullTranslations lacking a pgettext method (Python < 3.8 / custom)."""

        def gettext(self, message):
            if message == "ctx\x04Hello":
                return "Hola Contexto"
            return message

    i18n._TRANSLATIONS["legacy"] = LegacyTranslations()
    i18n._CURRENT.locale = "legacy"

    # Translated key match
    assert i18n.pgettext("ctx", "Hello") == "Hola Contexto"
    # Fallback when key is untranslated
    assert i18n.pgettext("ctx", "Missing") == "Missing"


def test_get_default_locale_path():
    path = i18n._get_default_locale_path()
    assert path is not None
    assert os.path.isabs(path)
    assert path.endswith("locale")


def test_get_default_locale_path_error_handling():
    with patch.object(i18n, "__file__", None):
        assert i18n._get_default_locale_path() is None


def test_threading_isolation():
    i18n._CURRENT.locale = "fr_FR"
    other_thread_locale = []

    def thread_target():
        other_thread_locale.append(getattr(i18n._CURRENT, "locale", None))

    thread = threading.Thread(target=thread_target)
    thread.start()
    thread.join()

    assert other_thread_locale == [None]
    assert i18n._CURRENT.locale == "fr_FR"
