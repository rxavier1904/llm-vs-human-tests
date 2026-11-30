import sys
from unittest.mock import MagicMock, patch
import pytest

import humanize.i18n as i18n


@pytest.fixture(autouse=True)
def reset_i18n_state():
    """Reset global i18n state before and after each test."""
    i18n.deactivate()
    original_translations = i18n._TRANSLATIONS.copy()
    yield
    i18n.deactivate()
    i18n._TRANSLATIONS.clear()
    i18n._TRANSLATIONS.update(original_translations)


def test_gettext_default_untranslated():
    assert i18n.gettext("Hello") == "Hello"


def test_ngettext_default_untranslated():
    assert i18n.ngettext("apple", "apples", 1) == "apple"
    assert i18n.ngettext("apple", "apples", 2) == "apples"


def test_gettext_noop():
    assert i18n.gettext_noop("some string") == "some string"
    assert i18n.gettext_noop("") == ""


def test_thousands_separator_default():
    assert i18n.thousands_separator() == ","


def test_thousands_separator_fr_fr():
    with patch("gettext.translation"):
        i18n.activate("fr_FR")
        assert i18n.thousands_separator() == " "


def test_thousands_separator_unknown_locale():
    with patch("gettext.translation"):
        i18n.activate("unknown_LOCALE")
        assert i18n.thousands_separator() == ","


def test_activate_with_explicit_path():
    mock_trans = MagicMock()
    with patch("gettext.translation", return_value=mock_trans) as mock_translation:
        result = i18n.activate("pt_BR", path="/custom/locale/path")

        assert result == mock_trans
        assert i18n._CURRENT.locale == "pt_BR"
        mock_translation.assert_called_once_with(
            "humanize", "/custom/locale/path", ["pt_BR"]
        )


def test_activate_with_default_path():
    mock_trans = MagicMock()
    with patch.object(i18n, "_get_default_locale_path", return_value="/default/path"):
        with patch("gettext.translation", return_value=mock_trans) as mock_translation:
            result = i18n.activate("es_ES")

            assert result == mock_trans
            assert i18n._CURRENT.locale == "es_ES"
            mock_translation.assert_called_once_with(
                "humanize", "/default/path", ["es_ES"]
            )


def test_activate_caching():
    mock_trans = MagicMock()
    with patch("gettext.translation", return_value=mock_trans) as mock_translation:
        i18n.activate("pt_BR", path="/path")
        i18n.activate("pt_BR", path="/path")

        assert mock_translation.call_count == 1


def test_activate_no_path_raises_exception():
    with patch.object(i18n, "_get_default_locale_path", return_value=None):
        with pytest.raises(Exception) as exc_info:
            i18n.activate("pt_BR", path=None)

        assert "Humanize cannot determinate the default location" in str(exc_info.value)


def test_deactivate():
    with patch("gettext.translation"):
        i18n.activate("fr_FR")
        assert i18n._CURRENT.locale == "fr_FR"
        assert i18n.thousands_separator() == " "

        i18n.deactivate()

        assert getattr(i18n._CURRENT, "locale", None) is None
        assert i18n.thousands_separator() == ","


def test_get_translation_fallback():
    i18n.deactivate()
    trans = i18n.get_translation()
    assert isinstance(trans, i18n.gettext_module.NullTranslations)


def test_pgettext_native_support():
    mock_trans = MagicMock()
    mock_trans.pgettext.return_value = "Olá"
    i18n._TRANSLATIONS["pt_BR"] = mock_trans
    i18n._CURRENT.locale = "pt_BR"

    assert i18n.pgettext("context", "Hello") == "Olá"
    mock_trans.pgettext.assert_called_once_with("context", "Hello")


def test_pgettext_fallback_untranslated():
    mock_trans = MagicMock(spec=["gettext"])
    key = "context\x04Hello"
    mock_trans.gettext.return_value = key
    i18n._TRANSLATIONS["pt_BR"] = mock_trans
    i18n._CURRENT.locale = "pt_BR"

    assert i18n.pgettext("context", "Hello") == "Hello"
    mock_trans.gettext.assert_called_once_with(key)


def test_pgettext_fallback_translated():
    mock_trans = MagicMock(spec=["gettext"])
    key = "context\x04Hello"
    mock_trans.gettext.return_value = "Olá"
    i18n._TRANSLATIONS["pt_BR"] = mock_trans
    i18n._CURRENT.locale = "pt_BR"

    assert i18n.pgettext("context", "Hello") == "Olá"
    mock_trans.gettext.assert_called_once_with(key)


def test_get_default_locale_path_valid():
    path = i18n._get_default_locale_path()
    assert path is not None
    assert path.endswith("locale")


def test_get_default_locale_path_file_is_none():
    with patch.object(i18n, "__file__", None):
        assert i18n._get_default_locale_path() is None
