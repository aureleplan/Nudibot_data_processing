# ==============================================================================
# --- CONFIGURATION DES FICHIERS ---
# ==============================================================================
FICHIER_KINOVEA_ENTREE = "Points/points_13185.txt"  # Ton fichier Kinovea d'origine
FICHIER_MULTI_SORTIE = FICHIER_KINOVEA_ENTREE # "points_13185_multi.txt"  # Le fichier final converti
PRECISION_TEMPS = 3  # Arrondi pour le temps (3 = millisecondes)
# ==============================================================================


def convertir_kinovea_vers_multi(
    fichier_entree, fichier_sortie, precision_temps=3
):
    """Convertit un fichier d'export Kinovea multi-paragraphes (# nom_du_point)

    vers un format CSV multi-colonnes aligné sur le temps (t, x1, y1, x2,
    y2...).
    """
    blocs = {}
    nom_point_actuel = None
    tous_les_temps = set()

    # --- 1. LECTURE ET PARSING DU FICHIER KINOVEA ---
    with open(fichier_entree, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            # Ignorer les métadonnées et en-têtes secondaires
            if not line or line.startswith("#Kinovea") or line.startswith("#T"):
                continue

            # Détection des paragraphes (# nom_du_point)
            if line.startswith("#"):
                nom_point_actuel = line.replace("#", "").strip()
                if nom_point_actuel not in blocs:
                    blocs[nom_point_actuel] = {}
                continue

            # Lecture des données (t, x, y)
            if nom_point_actuel:
                line_clean = line.replace(",", ".")
                parts = line_clean.split()

                if len(parts) >= 3:
                    try:
                        t = round(float(parts[0]), precision_temps)
                        x = float(parts[1])
                        y = float(parts[2])

                        blocs[nom_point_actuel][t] = (x, y)
                        tous_les_temps.add(t)
                    except ValueError:
                        continue

    # Trier les pas de temps dans l'ordre chronologique
    temps_tries = sorted(list(tous_les_temps))
    noms_points = list(blocs.keys())

    # --- 2. ÉCRITURE DU FICHIER AU FORMAT CIBLE ---
    with open(fichier_sortie, "w", encoding="utf-8") as f:
        # En-tête 1 : #multi:
        f.write("#multi:\n")

        # En-tête 2 : Noms des points avec virgules de séparation
        ligne_noms = "," + ",,".join(noms_points) + ",,\n"
        f.write(ligne_noms)

        # En-tête 3 : Symboles des colonnes (t,x,y,x,y,x,y...)
        ligne_axes = "t," + "x,y," * len(noms_points) + "\n"
        f.write(ligne_axes)

        # Corps de données
        for t in temps_tries:
            row = [f"{t:.3f}"]

            for nom_point in noms_points:
                if t in blocs[nom_point]:
                    x, y = blocs[nom_point][t]
                    row.append(f"{x}")
                    row.append(f"{y}")
                else:
                    # En cas de frame manquante
                    row.append("")
                    row.append("")

            f.write(",".join(row) + "\n")

    print(
        f"Conversion réussie ! {len(temps_tries)} pas de temps exportés pour {len(noms_points)} points."
    )
    print(f"Fichier généré : {fichier_sortie}")


# --- EXÉCUTION DU PROGRAMME ---
if __name__ == "__main__":
    convertir_kinovea_vers_multi(
        FICHIER_KINOVEA_ENTREE, FICHIER_MULTI_SORTIE, PRECISION_TEMPS
    )