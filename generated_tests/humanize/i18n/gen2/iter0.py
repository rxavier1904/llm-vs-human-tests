from unittest.mock import MagicMock, patch
import pytest

from humanize import i18n


@pytest.fixture(autouse=True)
def reset_i18n_state():
    """Fixture to isolate tests by restoring global i18n state."""
    original_locale = getattr(i18n._CURRENT, "locale", None)
    original_translations = i18n._TRANSLATIONS.copy()

    yield

    i18n._CURRENT.locale = original_locale
    i18n._TRANSLATIONS.clear()
    i18n._TRANSLATIONS.update(original_translations)


def test_deactivate_and_defaults():
    i18n.deactivate()
    assert getattr(i18n._CURRENT, "locale", None) is None
    assert i18n.gettext("Hello") == "Hello"
    assert i18n.ngettext("item", "items", 1) == "item"
    assert i18n.ngettext("item", "items", 2) == "items"
    assert i18n.thousands_separator() == ","


def test_gettext_noop():
    assert i18n.gettext_noop("Hello World") == "Hello World"
    assert i18n.gettext_noop("") == ""


def test_thousands_separator_defined_locale():
    i18n._CURRENT.locale = "fr_FR"
    assert i18n.thousands_separator() == " "


def test_thousands_separator_unknown_locale():
    i18n._CURRENT.locale = "es_ES"
    assert i18n.thousands_separator() == ","


def test_thousands_separator_no_locale():
    i18n.deactivate()
    assert i18n.thousands_separator() == ","


def test_activate_success_with_path():
    mock_trans = MagicMock()
    with patch("gettext.translation", return_value=mock_trans) as mock_gettext:
        res = i18n.activate("pt_BR", path="/custom/path")

        assert res == mock_trans
        assert i18n._CURRENT.locale == "pt_BR"
        mock_gettext.assert_called_once_with("humanize", "/custom/path", ["pt_BR"])


def test_activate_uses_cache():
    mock_trans = MagicMock()
    with patch("gettext.translation", return_value=mock_trans) as mock_gettext:
        i18n.activate("pt_BR", path="/custom/path")
        assert mock_gettext.call_count == 1

        # Second call with same locale should return cached translation without calling gettext
        i18n.activate("pt_BR", path="/custom/path")
        assert mock_gettext.call_count == 1


def test_activate_default_path():
    mock_trans = MagicMock()
    with (
        patch.object(i18n, "_get_default_locale_path", return_value="/default/locale"),
        patch("gettext.translation", return_value=mock_trans) as mock_gettext,
    ):
        i18n.activate("de_DE")
        mock_gettext.assert_called_once_with("humanize", "/default/locale", ["de_DE"])


def test_activate_no_path_raises_exception(monkeypatch):
    monkeypatch.setattr(i18n, "_get_default_locale_path", lambda: None)
    with pytest.raises(Exception, match="Humanize cannot determinate"):
        i18n.activate("fr_FR")


def test_gettext_with_active_translation():
    mock_trans = MagicMock()
    mock_trans.gettext.side_effect = lambda msg: f"tr_{msg}"
    i18n._TRANSLATIONS["mock_loc"] = mock_trans
    i18n._CURRENT.locale = "mock_loc"

    assert i18n.gettext("test") == "tr_test"
    mock_trans.gettext.assert_called_once_with("test")


def test_ngettext_with_active_translation():
    mock_trans = MagicMock()
    mock_trans.ngettext.return_value = "plural_translated"
    i18n._TRANSLATIONS["mock_loc"] = mock_trans
    i18n._CURRENT.locale = "mock_loc"

    res = i18n.ngettext("one", "many", 5)
    assert res == "plural_translated"
    mock_trans.ngettext.assert_called_once_with("one", "many", 5)


def test_pgettext_native_support():
    mock_trans = MagicMock()
    mock_trans.pgettext.return_value = "contextual_translation"
    i18n._TRANSLATIONS["mock_loc"] = mock_trans
    i18n._CURRENT.locale = "mock_loc"

    result = i18n.pgettext("context", "message")
    assert result == "contextual_translation"
    mock_trans.pgettext.assert_called_once_with("context", "message")


def test_pgettext_fallback_translated():
    mock_trans = MagicMock(spec=["gettext"])  # No pgettext attribute
    mock_trans.gettext.return_value = "fallback_translation"
    i18n._TRANSLATIONS["mock_loc"] = mock_trans
    i18n._CURRENT.locale = "mock_loc"

    result = i18n.pgettext("ctx", "msg")
    assert result == "fallback_translation"
    mock_trans.gettext.assert_called_once_with("ctx\x04msg")


def test_pgettext_fallback_untranslated():
    mock_trans = MagicMock(spec=["gettext"])
    mock_trans.gettext.side_effect = lambda key: key  # key returned unchanged
    i18n._TRANSLATIONS["mock_loc"] = mock_trans
    i18n._CURRENT.locale = "mock_loc"

    result = i18n.pgettext("ctx", "msg")
    assert result == "msg"


def test_get_default_locale_path():
    path = i18n._get_default_locale_path()
    assert path is None or (isinstance(path, str) and path.endswith("locale"))


def test_get_default_locale_path_name_error(monkeypatch):
    monkeypatch.delattr(i18n, "__file__", raising=False)
    assert i18n._get_default_locale_path() is None


def test_thread_locality():
    import threading

    i18n.deactivate()

    def worker():
        i18n._CURRENT.locale = "thread_locale"
        assert i18n._CURRENT.locale == "thread_locale"

    t = threading.Thread(target=worker)
    t.start()
    t.join()

    assert getattr(i18n._CURRENT, "locale", None) is None
