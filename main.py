import json
import requests


def get_dog_image_urls(breed: str) -> list:
    print(f"Ищу картинки для породы '{breed}'...")
    sub_breeds_url = f'https://dog.ceo/api/breed/{breed}/list'
    response = requests.get(sub_breeds_url)

    if response.status_code == 404:
        print(f"Ошибка: порода '{breed}' не найдена. Проверьте правильность написания.")
        return []

    sub_breeds = response.json().get('message', [])
    image_urls = []

    if sub_breeds:
        print(f"Найдено {len(sub_breeds)} под-пород. Получаю по одной картинке для каждой...")
        for sub_breed in sub_breeds:
            image_url = f'https://dog.ceo/api/breed/{breed}/{sub_breed}/images/random'
            resp = requests.get(image_url)
            image_urls.append(resp.json()['message'])
    else:
        print("Под-пород не найдено. Получаю одну картинку основной породы...")
        images_url = f'https://dog.ceo/api/breed/{breed}/images/random'
        resp = requests.get(images_url)
        image_urls.append(resp.json()['message'])

    print(f"Найдено {len(image_urls)} картинок для загрузки.")
    return image_urls


def create_yandex_folder(token: str, folder_name: str) -> bool:
    url = 'https://cloud-api.yandex.net/v1/disk/resources'
    headers = {'Authorization': f'OAuth {token}'}
    params = {'path': folder_name}
    response = requests.put(url, headers=headers, params=params)

    if response.status_code == 201:
        print(f"Папка '{folder_name}' успешно создана на Яндекс.Диске.")
        return True
    elif response.status_code == 409:
        print(f"Папка '{folder_name}' уже существует.")
        return True
    else:
        print("Ошибка при создании папки! Проверьте токен и название папки.")
        return False


def upload_file_from_url(token: str, source_url: str, destination_path: str):
    url = 'https://cloud-api.yandex.net/v1/disk/resources/upload'
    headers = {'Authorization': f'OAuth {token}'}
    params = {
        'path': destination_path,
        'url': source_url
    }
    response = requests.post(url, headers=headers, params=params)
    if response.status_code != 202:
        print(f"  - Ошибка при загрузке файла {source_url}")


if __name__ == '__main__':
    yandex_token = input("Введите ваш OAuth-токен для Яндекс.Диска: ").strip()
    breed_name = input("Введите породу собаки на английском (например, corgi): ").strip().lower()

    if not yandex_token or not breed_name:
        print("Токен или порода не были введены. Программа завершена.")
    else:
        dog_urls = get_dog_image_urls(breed_name)
        if dog_urls:
            if create_yandex_folder(yandex_token, breed_name):
                results_data = []
                print("\nНачинаю загрузку файлов на Яндекс.Диск...")
                for url in dog_urls:
                    file_name = url.split('/')[-1]
                    path_on_disk = f"{breed_name}/{file_name}"

                    print(f"Загружаю {file_name}...")
                    upload_file_from_url(yandex_token, url, path_on_disk)

                    results_data.append({
                        'file_name': file_name,
                        'yandex_disk_path': path_on_disk,
                        'source_url': url
                    })

                with open('results.json', 'w', encoding='utf-8') as f:
                    json.dump(results_data, f, ensure_ascii=False, indent=4)

                print("\nЗагрузка завершена! Отчет сохранен в файл results.json.")