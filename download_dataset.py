from icrawler.builtin import GoogleImageCrawler
import os

breeds = {
    "buffalo": [
        "Murrah buffalo",
        "Jaffarabadi buffalo",
        "Surti buffalo",
        "Mehsana buffalo",
        "Nagpuri buffalo",
        "Pandharpuri buffalo",
        "Banni buffalo",
        "Nili Ravi buffalo",
        "Toda buffalo",
        "Bhadawari buffalo"
    ],

    "cow": [
        "Gir cow",
        "Sahiwal cow",
        "Red Sindhi cow",
        "Ongole cow",
        "Kankrej cow",
        "Deoni cow",
        "Hariana cow",
        "Rathi cow",
        "Hallikar cow",
        "Tharparkar cow"
    ]
}

MAX_IMAGES = 20

for animal, breed_list in breeds.items():

    for breed in breed_list:

        folder = os.path.join(
            "dataset",
            animal,
            breed.lower().replace(" ", "_")
        )

        os.makedirs(folder, exist_ok=True)

        print(f"\nDownloading {breed}...")

        crawler = GoogleImageCrawler(
            storage={"root_dir": folder}
        )

        crawler.crawl(
            keyword=f"{breed} animal",
            max_num=MAX_IMAGES
        )

print("\n✅ Dataset Download Completed!")