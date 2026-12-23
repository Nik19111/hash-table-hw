"""
Домашнее задание: Хеш
Класс HashTable, метод resize, простая хеш-функция
и словарь на её основе.
"""

from collections.abc import Iterator


class HashTable:
    """Хеш-таблица с разрешением коллизий методом цепочек."""

    def __init__(self, capacity: int = 8):
        if capacity <= 0:
            raise ValueError("capacity должна быть положительным числом")
        self.capacity = capacity          # число ячеек (бакетов)
        self._buckets = [[] for _ in range(capacity)]
        self.size = 0                     # число сохранённых пар

    def _index(self, key) -> int:
        """Номер ячейки для ключа: простой хеш + остаток от деления."""
        return simple_hash(key) % self.capacity

    def insert(self, key, value) -> None:
        """Вставка или обновление пары (ключ, значение). Среднее O(1)."""
        bucket = self._buckets[self._index(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)   # ключ уже есть — обновляем значение
                return
        bucket.append((key, value))
        self.size += 1

    def search(self, key):
        """Поиск по ключу. Возвращает значение или None, если ключа нет."""
        for k, v in self._buckets[self._index(key)]:
            if k == key:
                return v
        return None

    def delete(self, key) -> bool:
        """Удаление ключа. Возвращает True, если ключ найден и удалён."""
        bucket = self._buckets[self._index(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self.size -= 1
                return True
        return False

    def resize(self) -> None:
        """Увеличивает число ячеек вдвое и перераспределяет все элементы."""
        old_buckets = self._buckets
        self.capacity *= 2
        self._buckets = [[] for _ in range(self.capacity)]
        # self.size не меняется: пары те же, меняется только раскладка по ячейкам
        for bucket in old_buckets:
            for key, value in bucket:
                self._buckets[self._index(key)].append((key, value))

    def __iter__(self) -> Iterator:
        """Итерация по парам (ключ, значение) — удобно для перебора элементов."""
        for bucket in self._buckets:
            for key, value in bucket:
                yield key, value

    def __repr__(self) -> str:
        pairs = ", ".join(f"{k!r}: {v!r}" for k, v in self)
        return f"HashTable({pairs})"


def simple_hash(s: str) -> int:
    """Хеш-функция строки: сумма ASCII-кодов всех символов."""
    return sum(ord(ch) for ch in s)


class SimpleStringDict:
    """Словарь 'строка -> хеш-значение' на основе simple_hash.

    Ключи — строки, значения — их хеши. add возвращает False,
    если ключ уже есть; get — хеш или None, если ключа нет.
    """

    def __init__(self):
        self._table = {}

    def add(self, key: str) -> bool:
        """Добавляет элемент, если ключа ещё нет. True — добавлен."""
        if key in self._table:
            return False
        self._table[key] = simple_hash(key)
        return True

    def get(self, key: str):
        """Возвращает хеш-значение ключа или None, если ключа нет."""
        return self._table.get(key)


# ----------------------------- Тесты ---------------------------------------

def run_tests() -> None:
    # --- K1: базовые операции HashTable ---
    ht = HashTable()
    ht.insert("apple", 1)
    ht.insert("banana", 2)
    assert ht.search("apple") == 1
    assert ht.search("banana") == 2
    assert ht.search("cherry") is None          # нет такого ключа
    ht.insert("apple", 10)                      # обновление значения
    assert ht.search("apple") == 10
    assert ht.delete("banana") is True
    assert ht.search("banana") is None
    assert ht.delete("banana") is False         # повторное удаление — нет ключа

    # --- коллизии: "ab" и "ba" дают одинаковый хеш (65+66) ---
    assert simple_hash("ab") == simple_hash("ba")
    ht.insert("ab", "A")
    ht.insert("ba", "B")
    assert ht.search("ab") == "A" and ht.search("ba") == "B"
    ht.delete("ab")
    assert ht.search("ba") == "B"               # сосед по цепочке не пострадал

    # --- K2: resize на таблице с начальным размером 5 и 10 элементами ---
    small = HashTable(capacity=5)
    assert small.capacity == 5
    keys = [f"key{i}" for i in range(10)]
    for i, k in enumerate(keys):
        small.insert(k, i)
    assert small.size == 10
    small.resize()
    assert small.capacity == 10
    assert small.size == 10                     # элементы не потерялись
    assert all(small.search(k) == i for i, k in enumerate(keys))
    assert len(set(small._index(k) for k in keys)) > 1  # раскладка изменилась

    # --- K3: simple_hash ---
    assert simple_hash("") == 0
    assert simple_hash("a") == 97
    assert simple_hash("ab") == 97 + 98
    assert simple_hash("hello") == sum(ord(c) for c in "hello") == 532

    # --- K4: словарь строк -> хеш-значения ---
    d = SimpleStringDict()
    assert d.add("cat") is True                 # добавлен
    assert d.add("cat") is False                # уже есть
    assert d.add("act") is True                 # другой ключ, тот же хеш
    assert d.get("cat") == simple_hash("cat") == d.get("act")
    assert d.get("dog") is None                 # нет ключа

    print("Все тесты пройдены!")


if __name__ == "__main__":
    run_tests()

    # Демонстрация K2: таблица с начальным размером 5, в неё добавляют 10 элементов
    print("\n--- Демонстрация resize ---")
    ht = HashTable(capacity=5)
    print(f"Начальная ёмкость: {ht.capacity}")
    for i in range(10):
        ht.insert(f"key{i}", i)
        if i in (0, 4, 9):
            print(f"  вставлено {ht.size} элементов, ёмкость: {ht.capacity}")
    ht.resize()
    print(f"После resize: ёмкость {ht.capacity}, элементов {ht.size}")
    print(f"Проверка: search('key7') = {ht.search('key7')}")

    # Демонстрация K4: словарь строк и их хеш-значений
    print("\n--- Демонстрация словаря на simple_hash ---")
    words = ["hello", "world", "python", "hash", "ab", "ba"]
    d = SimpleStringDict()
    for w in words:
        d.add(w)
        print(f"  {w!r}: {d.get(w)}")
