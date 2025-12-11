import os
import logging
import yaml


class FileCorrupted(Exception):
    pass


def logged(exc_type, mode="console"):
    def decorator(func):
        def wrapper(self, *args, **kwargs):
            try:
                return func(self, *args, **kwargs)

            except exc_type as e:
                if mode == "console":
                    logging.basicConfig(level=logging.ERROR)
                else:
                    logging.basicConfig(
                        filename="log.txt",
                        level=logging.ERROR,
                        filemode="a"
                    )

                logger = logging.getLogger(func.__name__)
                logger.error(f"Error in {func.__name__}: {str(e)}")
                raise e
        return wrapper
    return decorator


class FileWorker:
    def __init__(self, filename):
        self.filename = filename

        
        if not os.path.exists(filename):
            with open(filename, "w", encoding="utf-8") as f:
                yaml.dump([], f)

    @logged(FileCorrupted, mode="console")
    def read(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return data if data else []
        except:
            raise FileCorrupted("Помилка читання YAML файлу!")

    @logged(FileCorrupted, mode="file")
    def write(self, data):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                yaml.dump(data, f)
        except:
            raise FileCorrupted("Неможливо записати YAML файл!")

    @logged(FileCorrupted, mode="file")
    def append(self, data):
        try:
            old = self.read()

            if not isinstance(old, list):
                old = [old]

            old.append(data)

            with open(self.filename, "w", encoding="utf-8") as f:
                yaml.dump(old, f)

        except:
            raise FileCorrupted("Неможливо дописати у YAML файл!")


def main():
    try:
        print("Файл знаходиться тут:", os.path.abspath("data.yaml"))
        worker = FileWorker("data.yaml")

        while True:
            print("\n--- МЕНЮ ---")
            print("1 - Подивитись вміст файлу")
            print("2 - Додати нові дані")
            print("3 - Перезаписати файл")
            print("0 - Вийти")

            choice = input("Обери дію: ")

            if choice == "1":
                print("\nВміст файлу:")
                print(worker.read())

            elif choice == "2":
                key = input("Введи ключ (наприклад: name, age, city): ")
                value = input("Введи значення: ")

                
                if value.isdigit():
                    value = int(value)

                worker.append({key: value})
                print(" Дані додано!")

            elif choice == "3":
                key = input("Введи ключ: ")
                value = input("Введи значення: ")

                if value.isdigit():
                    value = int(value)

                worker.write({key: value})
                print(" Файл перезаписано!")

            elif choice == "0":
                print(" Вихід із програми")
                break

            else:
                print(" Невірний вибір!")

    except Exception as e:
        print("Помилка:", e)


if __name__ == "__main__":
    main()
