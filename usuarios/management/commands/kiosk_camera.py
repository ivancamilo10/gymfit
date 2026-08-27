from django.core.management.base import BaseCommand

from usuarios.face import identify_user
from usuarios.models import Attendance, CheckInMethod


class Command(BaseCommand):
    help = "Captura un fotograma con OpenCV y reconoce al socio (kiosco local)."

    def handle(self, *args, **options):
        try:
            import cv2
        except ImportError:
            self.stderr.write("Instala opencv-python para usar el kiosco de cámara.")
            return

        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            self.stderr.write("No se pudo abrir la webcam.")
            return

        self.stdout.write("Cámara lista. Pulsa ESPACIO para reconocer, ESC para salir.")
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            cv2.putText(
                frame,
                "ESPACIO: reconocer   ESC: salir",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (200, 255, 80),
                2,
            )
            cv2.imshow("GymFit kiosco", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                break
            if key == 32:
                ok, buf = cv2.imencode(".jpg", frame)
                if not ok:
                    continue
                user, scan = identify_user(buf.tobytes())
                if user:
                    Attendance.objects.create(user=user, method=CheckInMethod.FACIAL)
                    self.stdout.write(
                        self.style.SUCCESS(f"Bienvenido {user.get_full_name() or user.username}")
                    )
                    self.stdout.write(f"Hash: {scan.image_hash}  backend: {scan.backend}")
                else:
                    self.stdout.write(self.style.WARNING("Rostro no reconocido."))

        cam.release()
        cv2.destroyAllWindows()
