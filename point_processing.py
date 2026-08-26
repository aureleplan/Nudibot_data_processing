import math
import cv2

# --- CONFIGURATION ---
video_entree = "GH013217.MP4"
fichier_points = "Points/points_13217.txt"
video_sortie = "Videos/GH013217_tracking.mp4"
afficher_visualisation = False
trace = True  # Active le tracé des trajectoires continues

# ORIGINE DU REPÈRE : 'centre' ou 'haut_gauche'
origine_repere = "centre"


# --- INITIALISATION DE LA VIDÉO ---
cap = cv2.VideoCapture(video_entree)
if not cap.isOpened():
    print(f"Erreur : Impossible d'ouvrir la vidéo {video_entree}")
    raise SystemExit(1)

largeur = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
hauteur = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)


# --- FONCTION DE CONVERSION (COORDONNÉES RÉELLES -> PIXELS) ---
def coordonnees_en_pixels(
    x_reel, y_reel, img_largeur, img_hauteur, mode_origine="centre"
):
    if mode_origine == "haut_gauche":
        pixel_x = int(round(x_reel))
        pixel_y = int(round(img_hauteur - y_reel))
    else:  # 'centre'
        pixel_x = int(round(img_largeur / 2 + x_reel))
        pixel_y = int(round(img_hauteur / 2 - y_reel))

    return pixel_x, pixel_y


# --- LECTURE DU FICHIER DE TRACKING ---
def lire_points_par_frame(
    fichier_points, fps, largeur, hauteur, mode_origine="centre"
):
    points_par_frame = {}
    dernieres_valeurs = [None, None, None, None]

    try:
        with open(fichier_points, "r", encoding="utf-8") as fichier:
            for ligne in fichier:
                ligne = ligne.strip()
                if not ligne or ligne.startswith("#") or ligne.startswith("t,"):
                    continue

                colonnes = [val.strip() for val in ligne.split(",")]
                if not colonnes:
                    continue

                try:
                    t = float(colonnes[0])
                except ValueError:
                    continue

                points_du_temps = []
                for idx_groupe, (idx_x, idx_y) in enumerate(
                    [(1, 2), (3, 4), (5, 6), (7, 8)]
                ):
                    x_val = colonnes[idx_x] if idx_x < len(colonnes) else ""
                    y_val = colonnes[idx_y] if idx_y < len(colonnes) else ""

                    x_reel = None
                    y_reel = None

                    if x_val != "":
                        try:
                            x_reel = float(x_val)
                        except ValueError:
                            x_reel = None

                    if y_val != "":
                        try:
                            y_reel = float(y_val)
                        except ValueError:
                            y_reel = None

                    if x_reel is None and y_reel is None:
                        if dernieres_valeurs[idx_groupe] is not None:
                            x_reel, y_reel = dernieres_valeurs[idx_groupe]
                    else:
                        if (
                            x_reel is None
                            and dernieres_valeurs[idx_groupe] is not None
                        ):
                            x_reel = dernieres_valeurs[idx_groupe][0]
                        if (
                            y_reel is None
                            and dernieres_valeurs[idx_groupe] is not None
                        ):
                            y_reel = dernieres_valeurs[idx_groupe][1]

                    if x_reel is not None and y_reel is not None:
                        dernieres_valeurs[idx_groupe] = (x_reel, y_reel)
                        points_du_temps.append((x_reel, y_reel, idx_groupe))

                if not points_du_temps:
                    continue

                frame_idx = int(round(t * fps))
                for x_reel, y_reel, idx_groupe in points_du_temps:
                    px, py = coordonnees_en_pixels(
                        x_reel, y_reel, largeur, hauteur, mode_origine
                    )
                    points_par_frame.setdefault(frame_idx, []).append(
                        (px, py, idx_groupe)
                    )

        print(
            f"Chargement réussi : {len(points_par_frame)} frames avec points extraits."
        )
        return points_par_frame
    except Exception as e:
        print(f"Erreur lors de la lecture du fichier texte : {e}")
        cap.release()
        raise


points_par_frame = lire_points_par_frame(
    fichier_points, fps, largeur, hauteur, origine_repere
)

# --- TRAITEMENT DE LA VIDÉO ---
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(video_sortie, fourcc, fps, (largeur, hauteur))

liaisons = [(0, 3), (1, 2), (2, 3)]
couleurs = [(0, 0, 255), (0, 255, 0), (255, 255, 0), (255, 0, 255)]

# Historique des coordonnées pour chaque point : {idx_point: [(x1, y1), (x2, y2), ...]}
historique_trajectoires = {0: [], 1: [], 2: [], 3: []}

frame_actuelle = 0
print("Application du tracking sur la vidéo...")

if afficher_visualisation:
    cv2.namedWindow("Tracking Visualisation", cv2.WINDOW_NORMAL)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    pts_dict_actuel = {}
    if frame_actuelle in points_par_frame:
        for px, py, idx_groupe in points_par_frame[frame_actuelle]:
            if 0 <= px < largeur and 0 <= py < hauteur:
                pts_dict_actuel[idx_groupe] = (px, py)
                if trace:
                    historique_trajectoires[idx_groupe].append((px, py))

    # 1. Tracé des lignes de trajectoire (trace continue des points passés)
    if trace:
        for idx_groupe, pts in historique_trajectoires.items():
            if len(pts) > 1:
                couleur = couleurs[idx_groupe % len(couleurs)]
                for i in range(1, len(pts)):
                    cv2.line(frame, pts[i - 1], pts[i], couleur, 2)

    # 2. Tracé des segments de la frame courante uniquement
    for idx_a, idx_b in liaisons:
        if idx_a in pts_dict_actuel and idx_b in pts_dict_actuel:
            cv2.line(
                frame, pts_dict_actuel[idx_a], pts_dict_actuel[idx_b], (0, 0, 255), 2
            )

    # 3. Tracé des points actuels uniquement (par-dessus les segments et traces)
    for idx_groupe, (px, py) in pts_dict_actuel.items():
        couleur = couleurs[idx_groupe % len(couleurs)]
        cv2.circle(frame, (px, py), 5, couleur, -1)
        cv2.circle(frame, (px, py), 6, (255, 255, 255), 1)

    out.write(frame)

    if afficher_visualisation:
        cv2.imshow("Tracking Visualisation", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    frame_actuelle += 1

cap.release()
out.release()

if afficher_visualisation:
    cv2.destroyAllWindows()

print(f"Vidéo enregistrée sous : {video_sortie}")