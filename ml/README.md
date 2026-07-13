# Breed Classification Model

Expected dataset layout:

```text
dataset/
  cattle/
    gir/
    kankrej/
  buffalo/
    murrah/
    banni/
```

For `image_dataset_from_directory`, either point `--dataset` to a flattened folder containing one directory per class, or create symlinks/copies from the nested cattle and buffalo directories into a training root.

Train:

```bash
python ml/train.py --dataset dataset_flat --output ml/artifacts
```

Predict:

```bash
python ml/predict.py sample.jpg
```
