import cv2
import numpy as np

# --- CONFIGURATION ---
video_path = "GH013217_tracking_trace.mp4"
output_path = "chronophotographie_13217_4.jpg"

t_start = 8.5  # Temps de début (secondes)
t_end = 10.6  # Temps de fin (secondes)
T = 0.1  # Intervalle entre deux images (secondes)
t0 = 1.0  # Instant de l'image de fond pour la soustraction (secondes)

# Seuil de différence de luminosité pour considérer un pixel en mouvement (0-255)
seuil_difference = 30


# --- FONCTIONS UTILITAIRES ---
def get_frame_at_time(cap, time_sec, fps):
    frame_idx = int(round(time_sec * fps))
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    if not ret:
        raise ValueError(
            f"Impossible de lire la frame à t = {time_sec}s (index: {frame_idx})"
        )
    return frame


# --- TRAITEMENT ---
cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print(f"Erreur : Impossible d'ouvrir la vidéo {video_path}")
    raise SystemExit(1)

fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duree_video = total_frames / fps

print(f"Vidéo chargée : {fps:.2f} FPS, durée totale : {duree_video:.2f}s")

# 1. Extraction de l'image de fond à t0
background_bgr = get_frame_at_time(cap, t0, fps)
background_gray = cv2.cvtColor(background_bgr, cv2.COLOR_BGR2GRAY)
background_gray = cv2.GaussianBlur(background_gray, (5, 5), 0)

# L'image finale commence comme une copie du fond de référence
resultat = background_bgr.copy()

# 2. Parcours des instants à superposer
temps_actuel = t_start
nb_frames_ajoutees = 0

kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))

while temps_actuel <= t_end:
    frame_idx = int(round(temps_actuel * fps))
    if frame_idx >= total_frames:
        break

    frame_bgr = get_frame_at_time(cap, temps_actuel, fps)

    # Conversion en niveaux de gris + flou pour réduire le bruit
    frame_gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    frame_gray = cv2.GaussianBlur(frame_gray, (5, 5), 0)

    # Soustraction de fond : différence absolue avec le fond à t0
    diff = cv2.absdiff(frame_gray, background_gray)

    # Seuillage pour créer le masque binaire de l'objet
    _, mask = cv2.threshold(diff, seuil_difference, 255, cv2.THRESH_BINARY)

    # Nettoyage morphologique (supprime le petit bruit et comble les trous)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel, iterations=2)

    # Superposition : copier uniquement les pixels de l'avant-plan sur l'image finale
    masque_3d = mask[:, :, np.newaxis] == 255
    np.copyto(resultat, frame_bgr, where=masque_3d)

    nb_frames_ajoutees += 1
    temps_actuel += T

cap.release()

# 3. Sauvegarde et affichage
cv2.imwrite(output_path, resultat)
print(
    f"Terminé : {nb_frames_ajoutees} poses superposées. Image enregistrée sous '{output_path}'"
)
