import csv
import matplotlib.pyplot as plt

fichier_angles = 'angles_13235.txt'
temps_reel = True
pas_animation = 5
pause_s = 0.01


def lire_angles(chemin_fichier):
	front_angles = []
	back_angles = []

	with open(chemin_fichier, 'r', encoding='utf-8') as fichier:
		lecteur = csv.DictReader(fichier)
		for ligne in lecteur:
			try:
				front_angles.append(float(ligne['front_angle']))
				back_angles.append(float(ligne['back_angle']))
			except (ValueError, KeyError, TypeError):
				continue

	return front_angles, back_angles


def tracer_hysteresis(front_angles, back_angles, en_temps_reel=False, pas=1, pause=0.01):
	if not front_angles or not back_angles:
		raise ValueError('Aucune donnée exploitable dans le fichier d angles')

	plt.figure(figsize=(7, 6))
	plt.xlabel('front_angle (deg)')
	plt.ylabel('back_angle (deg)')
	plt.title('Hysteresis: back_angle vs front_angle')
	plt.grid(True, alpha=0.3)

	if en_temps_reel:
		plt.ion()
		ligne, = plt.plot([], [], color='tab:blue', linewidth=1.2)
		scatter = plt.scatter([], [], s=9, color='tab:orange', alpha=0.65)

		pas = max(1, int(pas))
		for i in range(1, len(front_angles) + 1, pas):
			xs = front_angles[:i]
			ys = back_angles[:i]
			ligne.set_data(xs, ys)
			scatter.set_offsets(list(zip(xs, ys)))
			plt.xlim(min(front_angles), max(front_angles))
			plt.ylim(min(back_angles), max(back_angles))
			plt.draw()
			plt.pause(pause)

		# Assure que le dernier segment est bien affiché.
		ligne.set_data(front_angles, back_angles)
		scatter.set_offsets(list(zip(front_angles, back_angles)))
		plt.ioff()
	else:
		plt.plot(front_angles, back_angles, color='tab:blue', linewidth=1.2)
		plt.scatter(front_angles, back_angles, s=9, color='tab:orange', alpha=0.65)

	plt.tight_layout()
	plt.show()


if __name__ == '__main__':
	fronts, backs = lire_angles(fichier_angles)
	tracer_hysteresis(fronts, backs, en_temps_reel=temps_reel, pas=pas_animation, pause=pause_s)
