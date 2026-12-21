from store import KeyValueStore
import pytest

def test_put_and_get():
    # Arrange
    store = KeyValueStore()

    # Act
    store.put("name", "Darius")
    
    # Assert
    assert store.get("name") == "Darius"

def test_overwrite_existing_key():
    # Arrange
    store = KeyValueStore()
    store.put("name", "Darius")

    # Act
    store.put("name", "Val")

    # Assert
    assert store.get("name") == "Val"

def test_delete_existing_key():
    # Arrange
    store = KeyValueStore()
    store.put("name", "Darius")

    # Act
    removed_value = store.delete("name")

    # Assert
    assert removed_value == "Darius" # Ensure it returns the correct value
    with pytest.raises(KeyError): # Ensure the key no longer exists in the store
        store.get("name")

def test_key_whitespace_normalization():
    # Arrange
    store = KeyValueStore()

    # Act
    store.put(" name ", "Darius")

    # Assert
    assert store.get("name") == "Darius"
    assert store.get(" name") == "Darius"
    assert store.get("name ") == "Darius"
    assert store.get(" name ") == "Darius"

def test_empty_key_value():
    # Arrange
    store = KeyValueStore()

    # Act & Assert
    with pytest.raises(ValueError):
        store.put("", "test")

def test_empty_string_value():
    # Arrange
    store = KeyValueStore()

    # Act
    store.put("name", "")

    # Assert
    assert store.get("name") == ""


def test_get_nonexistent_key():
    store = KeyValueStore()

    with pytest.raises(KeyError):
        store.get("missing")


def test_delete_nonexistent_key():
    store = KeyValueStore()

    with pytest.raises(KeyError):
        store.delete("missing")


def test_non_string_key():
    store = KeyValueStore()

    with pytest.raises(TypeError):
        store.put(123, "Darius")
    with pytest.raises(TypeError):
        store.get(123)
    with pytest.raises(TypeError):
        store.delete(123)


def test_non_string_value():
    store = KeyValueStore()
    store.put("name", "Darius")

    with pytest.raises(TypeError):
        store.put("name", 123)

    # A rejected update should leave the original value intact.
    assert store.get("name") == "Darius"


def test_whitespace_only_key():
    store = KeyValueStore()
    key = " \t\n"

    with pytest.raises(ValueError):
        store.put(key, "Darius")
    with pytest.raises(ValueError):
        store.get(key)
    with pytest.raises(ValueError):
        store.delete(key)


def test_independent_store_instances():
    first = KeyValueStore()
    second = KeyValueStore()

    first.put("name", "Darius")
    with pytest.raises(KeyError):
        second.get("name")

    # The same key can hold different values in separate stores.
    second.put("name", "Val")
    assert first.get("name") == "Darius"
    assert second.get("name") == "Val"