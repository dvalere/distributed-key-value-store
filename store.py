from threading import Lock

class KeyValueStore:
    def __init__(self) -> None:
        self._store: dict[str, str] = {}
        self._lock = Lock()

    def _validate_key(self, key: str) -> str:
        # Check whether the key is a string
        # Strip whitespace
        # Check whether the stripped key is empty
        # Return normalized key
        if not isinstance(key, str):
            raise TypeError("Key must be string")
        key = key.strip()
        if not key:
            raise ValueError("Key must not be empty or have whitespace.")
        
        return key
    
    def put(self, key: str, value: str) -> None:
        # Inserts or updates
        # If the key or value are not strings, raise a type error
        # If the stripped key does not have any characters, raise a value error
        # We strip keys before adding them just to maintain consistency
        key = self._validate_key(key)

        if not isinstance(value, str):
            raise TypeError("Both key and value must be strings.")
        
        with self._lock:
            self._store[key] = value

    def get(self, key: str) -> str:
        # Retrieve value
        # Save it
        # Python key errors are built in, so we don't need to add a check for the key's existence
        key = self._validate_key(key)

        with self._lock:
            return self._store[key]

    def delete(self, key: str) -> str:
        key = self._validate_key(key)
        
        with self._lock:
            return self._store.pop(key)

    def increment(self, key: str) -> int:
        key = self._validate_key(key)
        with self._lock:
            value = int(self._store.get(key, 0))
            value += 1
            self._store[key] = str(value)
            return value