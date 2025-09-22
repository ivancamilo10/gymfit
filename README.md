# Funcionalidades principales de GymFit

## 🔹 Usuarios
- Registro y login.
- Perfil con datos personales y membresía activa.
- Visualización de rutinas asignadas.
- Historial de pagos y asistencia.

## 🔹 Reconocimiento facial
- Usar **OpenCV** + **face_recognition** en Python para capturar imagen desde la webcam del PC.
- Identificar al usuario registrado y hacer login automático.
- Guardar fotos de entrenamiento para entrenamiento de modelos y verificación.

## 🔹 Rutinas y planes
- CRUD de rutinas: Crear, Leer, Actualizar, Eliminar.
- Cada usuario ve sus rutinas asignadas.
- Posibilidad de asignar rutinas por nivel de experiencia.

## 🔹 Vista de administrador
- Dashboard con lista de usuarios registrados.
- Visualización de membresías activas, pagos y asistencia.
- Gestión de rutinas y asignación a usuarios.
- Estadísticas: cantidad de usuarios, pagos pendientes, usuarios que asistieron hoy.

## 🔹 Seguridad
- Autenticación y permisos (solo admin puede ver dashboard completo).
- Validación de datos.
- En el reconocimiento facial, usar hash de imagen para seguridad.

---

## 3️⃣ Tecnologías recomendadas

| Funcionalidad        | Tecnología / Librería                        |
|---------------------|---------------------------------------------|
| Backend             | Django, Django REST Framework (opcional API)|
| Base de datos       | SQLite (desarrollo) o PostgreSQL/MySQL (producción) |
| Frontend            | HTML, CSS, JS, Bootstrap / Tailwind        |
| Autenticación       | Django Auth + reconocimiento facial         |
| Reconocimiento facial| OpenCV, face_recognition                     |
| Video/Webcam        | OpenCV para capturar imagen en tiempo real |
| Dashboard admin     | Django Admin + templates personalizadas    |

---

## 4️⃣ Flujo de uso del sistema
1. Usuario llega al gimnasio.
2. Se registra manualmente o se le asigna reconocimiento facial.
3. Usuario se acerca a la cámara → sistema reconoce y muestra su perfil.
4. Puede ver rutinas, historial de pagos y actualizar datos.
5. Admin puede ver todos los usuarios, asignar rutinas, pagos y asistir a reportes.
