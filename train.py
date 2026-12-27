import cv2
import os
import numpy as np

faces = []
labels = []
names = sorted(os.listdir("dataset"))

for label, name in enumerate(names):
    folder = f"dataset/{name}"
    for file in os.listdir(folder):
        img = cv2.imread(os.path.join(folder, file), cv2.IMREAD_GRAYSCALE)
        if img is not None:
            faces.append(img)
            labels.append(label)

with open("names.txt", "w") as file:
    file.write("\n".join(names))

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(faces, np.array(labels))
recognizer.write("trainer.yml")

print("Seekh gaya:", names)