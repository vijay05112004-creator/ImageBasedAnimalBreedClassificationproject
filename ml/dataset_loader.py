import json
from pathlib import Path

import cv2
import numpy as np

IMAGE_SIZE = (224, 224)
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

BREED_METADATA = {
    "Gir": {
        "species": "Cow",
        "origin": "Gujarat",
        "milk_yield": "12-20 litres/day",
        "description": "A hardy Indian dairy cattle breed with a convex forehead, long ears, and strong heat tolerance.",
        "characteristics": ["Red coat", "Long ears", "Convex forehead", "Heat resistant"],
        "average_weight": "385-545 kg",
        "climate": "Hot and semi-arid tropical regions",
        "purpose": "Dairy",
        "interesting_facts": ["Gir cattle are widely used in tropical dairy improvement programs.", "Their long pendulous ears help with heat dissipation."],
    },
    "Sahiwal": {
        "species": "Cow",
        "origin": "Punjab",
        "milk_yield": "10-18 litres/day",
        "description": "A high-yielding zebu dairy cattle breed known for reddish-brown coat and loose skin.",
        "characteristics": ["Reddish brown coat", "Loose skin", "Docile", "High butterfat milk"],
        "average_weight": "400-500 kg",
        "climate": "Hot, humid, and irrigated plains",
        "purpose": "Dairy",
        "interesting_facts": ["Sahiwal is one of the highest milk-yielding indigenous cattle breeds.", "It is valued for tick resistance and heat tolerance."],
    },
    "Kankrej": {
        "species": "Cow",
        "origin": "Gujarat and Rajasthan",
        "milk_yield": "8-12 litres/day",
        "description": "A dual-purpose cattle breed with grey coat, lyre-shaped horns, and a pronounced hump.",
        "characteristics": ["Grey coat", "Large lyre horns", "Large hump", "Hardy build"],
        "average_weight": "430-550 kg",
        "climate": "Dry and semi-arid regions",
        "purpose": "Dairy and draught",
        "interesting_facts": ["Kankrej bulls are known for powerful draught work.", "The breed is also called Wadhiar in parts of Gujarat."],
    },
    "Ongole": {
        "species": "Cow",
        "origin": "Andhra Pradesh",
        "milk_yield": "5-10 litres/day",
        "description": "A muscular white cattle breed recognized for draught strength, disease resistance, and large hump.",
        "characteristics": ["White coat", "Huge hump", "Muscular body", "Disease resistant"],
        "average_weight": "450-650 kg",
        "climate": "Hot coastal and inland tropical regions",
        "purpose": "Draught and dual-purpose",
        "interesting_facts": ["Ongole genetics contributed to several Brahman cattle lines.", "The breed is admired for strength and disease resistance."],
    },
    "Red Sindhi": {
        "species": "Cow",
        "origin": "Sindh and western India",
        "milk_yield": "8-15 litres/day",
        "description": "A red dairy cattle breed valued for heat tolerance and regular milk production.",
        "characteristics": ["Red coat", "Heat tolerant", "Regular lactation", "Easy to manage"],
        "average_weight": "340-450 kg",
        "climate": "Hot arid and semi-arid regions",
        "purpose": "Dairy",
        "interesting_facts": ["Red Sindhi cattle adapt well outside India and Pakistan.", "They are often selected for reliable lactation under heat stress."],
    },
    "Tharparkar": {
        "species": "Cow",
        "origin": "Rajasthan",
        "milk_yield": "8-14 litres/day",
        "description": "A resilient cattle breed adapted to arid and semi-arid regions.",
        "characteristics": ["Drought tolerant", "Light grey coat", "Good milk yield", "Arid-zone adapted"],
        "average_weight": "380-500 kg",
        "climate": "Arid and semi-arid desert margins",
        "purpose": "Dairy and draught",
        "interesting_facts": ["Tharparkar is also known as White Sindhi.", "It performs well where fodder and water are limited."],
    },
    "Hallikar": {
        "species": "Cow",
        "origin": "Karnataka",
        "milk_yield": "2-5 litres/day",
        "description": "A compact draught cattle breed known for stamina and field utility.",
        "characteristics": ["Draught type", "Compact build", "Hardy", "Good stamina"],
        "average_weight": "300-430 kg",
        "climate": "Dry tropical plateau",
        "purpose": "Draught",
        "interesting_facts": ["Hallikar is one of Karnataka's important draught breeds.", "It is valued for agility and endurance."],
    },
    "Deoni": {
        "species": "Cow",
        "origin": "Maharashtra, Karnataka, and Telangana",
        "milk_yield": "5-9 litres/day",
        "description": "A dual-purpose cattle breed with moderate milk production and strong draught ability.",
        "characteristics": ["Dual-purpose", "Hardy", "Moderate milk yield", "Good draught ability"],
        "average_weight": "350-500 kg",
        "climate": "Semi-arid Deccan regions",
        "purpose": "Dairy and draught",
        "interesting_facts": ["Deoni cattle are common near the Maharashtra-Karnataka-Telangana border.", "The breed is recognized for hardiness and farm utility."],
    },
    "Hariana": {
        "species": "Cow",
        "origin": "Haryana, Uttar Pradesh, and Rajasthan",
        "milk_yield": "5-10 litres/day",
        "description": "A hardy dual-purpose cattle breed known for draught utility, heat tolerance, and steady milk production.",
        "characteristics": ["Dual-purpose", "Heat tolerant", "Strong draught ability", "White to light grey coat"],
        "average_weight": "350-500 kg",
        "climate": "Hot northern plains",
        "purpose": "Dairy and draught",
        "interesting_facts": ["Hariana cattle are closely associated with traditional farming systems.", "The breed is known for strong bullocks."],
    },
    "Rathi": {
        "species": "Cow",
        "origin": "Rajasthan",
        "milk_yield": "6-12 litres/day",
        "description": "A compact dairy breed from northwestern India, appreciated for steady milk yield under harsh climates.",
        "characteristics": ["Hardy", "Efficient feeder", "Suitable for dry zones", "Brown patches"],
        "average_weight": "280-420 kg",
        "climate": "Arid and semi-arid zones",
        "purpose": "Dairy",
        "interesting_facts": ["Rathi cattle are adapted to Rajasthan's dry conditions.", "They are efficient producers under low-input systems."],
    },
    "Murrah": {
        "species": "Buffalo",
        "origin": "Haryana/Punjab",
        "milk_yield": "18-30 litres/day",
        "description": "India's premier dairy buffalo breed, known for jet black coat and small tightly curled horns.",
        "characteristics": ["Jet black coat", "Curled horns", "Compact dairy body", "High milk yield"],
        "average_weight": "450-650 kg",
        "climate": "Hot northern plains with good water access",
        "purpose": "Dairy",
        "interesting_facts": ["Murrah is widely used for buffalo breed improvement.", "Its tightly curled horns are a classic visual marker."],
    },
    "Jaffarabadi": {
        "species": "Buffalo",
        "origin": "Gujarat",
        "milk_yield": "8-14 litres/day",
        "description": "A large buffalo breed with massive head, broad forehead, and very large drooping horns.",
        "characteristics": ["Huge body", "Drooping horns", "Broad forehead", "Massive head"],
        "average_weight": "550-800 kg",
        "climate": "Coastal and semi-arid Gujarat",
        "purpose": "Dairy",
        "interesting_facts": ["Jaffarabadi is among the heaviest Indian buffalo breeds.", "Its broad forehead and heavy horns are distinctive."],
    },
    "Mehsana": {
        "species": "Buffalo",
        "origin": "Gujarat",
        "milk_yield": "6-12 litres/day",
        "description": "A productive dairy buffalo breed developed from Murrah and Surti lineage.",
        "characteristics": ["Black coat", "Curved horns", "Long body", "Good lactation length"],
        "average_weight": "430-600 kg",
        "climate": "Semi-arid western India",
        "purpose": "Dairy",
        "interesting_facts": ["Mehsana combines traits associated with Murrah and Surti buffaloes.", "It is popular in organized dairy herds in Gujarat."],
    },
    "Surti": {
        "species": "Buffalo",
        "origin": "Gujarat",
        "milk_yield": "5-10 litres/day",
        "description": "A medium-sized dairy buffalo breed often showing white markings and sickle-shaped horns.",
        "characteristics": ["White markings", "Flat sickle horns", "Rich milk", "Efficient feeder"],
        "average_weight": "400-550 kg",
        "climate": "Humid to semi-arid western India",
        "purpose": "Dairy",
        "interesting_facts": ["Surti buffalo milk is valued for fat content.", "The breed is known for efficient feed conversion."],
    },
    "Nagpuri": {
        "species": "Buffalo",
        "origin": "Maharashtra",
        "milk_yield": "5-10 litres/day",
        "description": "A hardy buffalo breed recognized by very long curved horns and lean body.",
        "characteristics": ["Very long horns", "Lean body", "Hardy", "Dry-region adapted"],
        "average_weight": "400-525 kg",
        "climate": "Hot and dry regions",
        "purpose": "Dairy and draught",
        "interesting_facts": ["Nagpuri buffaloes are famous for long horns.", "They are adapted to low-rainfall areas of Maharashtra."],
    },
    "Pandharpuri": {
        "species": "Buffalo",
        "origin": "Maharashtra",
        "milk_yield": "6-12 litres/day",
        "description": "A dairy buffalo breed known for extremely long backward sword-shaped horns.",
        "characteristics": ["Extremely long backward horns", "Dairy type", "Good milk production"],
        "average_weight": "400-550 kg",
        "climate": "Semi-arid Maharashtra",
        "purpose": "Dairy",
        "interesting_facts": ["Pandharpuri horns can be remarkably long.", "The breed is associated with the Solapur region."],
    },
    "Bhadawari": {
        "species": "Buffalo",
        "origin": "Uttar Pradesh and Madhya Pradesh",
        "milk_yield": "5-8 litres/day",
        "description": "A coppery-brown buffalo breed valued for high-fat milk.",
        "characteristics": ["Coppery coat", "High fat milk", "Medium body"],
        "average_weight": "350-500 kg",
        "climate": "Hot ravine and riverine regions",
        "purpose": "Dairy",
        "interesting_facts": ["Bhadawari milk is known for very high fat.", "The coppery coat helps distinguish it from black buffalo breeds."],
    },
    "Nili Ravi": {
        "species": "Buffalo",
        "origin": "Punjab",
        "milk_yield": "8-15 litres/day",
        "description": "A dairy buffalo breed with black body, white markings, and strong production potential.",
        "characteristics": ["Black body", "White markings", "Good milk yield"],
        "average_weight": "450-650 kg",
        "climate": "Irrigated plains",
        "purpose": "Dairy",
        "interesting_facts": ["Nili Ravi is important in Punjab dairy systems.", "White forehead and tail markings are common identifiers."],
    },
    "Toda": {
        "species": "Buffalo",
        "origin": "Nilgiri Hills",
        "milk_yield": "3-7 litres/day",
        "description": "A hill buffalo breed adapted to the Nilgiri region.",
        "characteristics": ["Hill adapted", "Strong body", "Distinctive horns"],
        "average_weight": "380-550 kg",
        "climate": "Cool hill climate",
        "purpose": "Dairy and cultural utility",
        "interesting_facts": ["Toda buffaloes are closely linked with Toda pastoral culture.", "They are adapted to the Nilgiri hills."],
    },
    "Marathwadi": {
        "species": "Buffalo",
        "origin": "Marathwada region of Maharashtra",
        "milk_yield": "4-8 litres/day",
        "description": "A hardy buffalo breed adapted to dry regions, valued for low-input management and local dairy use.",
        "characteristics": ["Hardy", "Dry region adapted", "Low-input management", "Medium body"],
        "average_weight": "350-500 kg",
        "climate": "Dry tropical regions",
        "purpose": "Dairy",
        "interesting_facts": ["Marathwadi buffaloes are suited to drought-prone areas.", "They are maintained by smallholder dairy farmers."],
    },
}


def normalize_breed(folder_name):
    return folder_name.replace("_", " ").replace("-", " ").title()


def write_metadata(output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(BREED_METADATA, indent=2), encoding="utf-8")


def list_image_records(dataset_dir):
    dataset_path = Path(dataset_dir)
    records = []
    for image_path in sorted(dataset_path.rglob("*")):
        if image_path.suffix.lower() not in EXTENSIONS:
            continue
        species_folder = image_path.parent.parent.name.lower()
        if species_folder in {"cow", "cattle"}:
            species = "Cow"
        elif species_folder == "buffalo":
            species = "Buffalo"
        else:
            continue
        breed = normalize_breed(image_path.parent.name)
        if breed not in BREED_METADATA:
            continue
        records.append({"path": image_path, "species": species, "breed": breed})
    if not records:
        raise ValueError("Dataset folder is empty.")
    return records


def preprocess_bgr(image):
    image = cv2.resize(image, IMAGE_SIZE, interpolation=cv2.INTER_AREA)
    image = cv2.fastNlMeansDenoisingColored(image, None, 7, 7, 7, 21)

    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    l_channel = clahe.apply(l_channel)
    image = cv2.cvtColor(cv2.merge((l_channel, a_channel, b_channel)), cv2.COLOR_LAB2BGR)

    ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
    y_channel, cr_channel, cb_channel = cv2.split(ycrcb)
    y_channel = cv2.equalizeHist(y_channel)
    image = cv2.cvtColor(cv2.merge((y_channel, cr_channel, cb_channel)), cv2.COLOR_YCrCb2BGR)

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.normalize(hsv[:, :, 1], None, 0, 255, cv2.NORM_MINMAX)
    hsv[:, :, 2] = cv2.normalize(hsv[:, :, 2], None, 0, 255, cv2.NORM_MINMAX)
    image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    background = cv2.GaussianBlur(image, (0, 0), 11)
    image = cv2.addWeighted(image, 1.3, background, -0.3, 8)
    return cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)


def read_preprocessed_rgb(image_path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"Unable to read image: {image_path}")
    return cv2.cvtColor(preprocess_bgr(image), cv2.COLOR_BGR2RGB)


def augment_bgr(image):
    height, width = image.shape[:2]
    outputs = [image]
    center = (width // 2, height // 2)
    for angle in (-15, 15):
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        outputs.append(cv2.warpAffine(image, matrix, (width, height), borderMode=cv2.BORDER_REFLECT))
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    for delta in (-30, 30):
        shifted = hsv.copy()
        shifted[:, :, 2] = np.clip(shifted[:, :, 2].astype(np.int16) + delta, 0, 255).astype(np.uint8)
        outputs.append(cv2.cvtColor(shifted, cv2.COLOR_HSV2BGR))
    outputs.append(cv2.flip(image, 1))
    crop_h, crop_w = int(height * 0.86), int(width * 0.86)
    y0, x0 = (height - crop_h) // 2, (width - crop_w) // 2
    outputs.append(cv2.resize(image[y0:y0 + crop_h, x0:x0 + crop_w], (width, height)))
    zoomed = cv2.resize(image, None, fx=1.12, fy=1.12)
    zy, zx = zoomed.shape[:2]
    y0, x0 = (zy - height) // 2, (zx - width) // 2
    outputs.append(zoomed[y0:y0 + height, x0:x0 + width])
    return outputs


def load_numpy_dataset(dataset_dir, augment=False):
    images = []
    breeds = []
    species = []
    for record in list_image_records(dataset_dir):
        original = cv2.imread(str(record["path"]))
        if original is None:
            continue
        variants = augment_bgr(original) if augment else [original]
        for image in variants:
            images.append(cv2.cvtColor(preprocess_bgr(image), cv2.COLOR_BGR2RGB))
            breeds.append(record["breed"])
            species.append(record["species"])
    return np.asarray(images, dtype=np.float32), np.asarray(breeds), np.asarray(species)
