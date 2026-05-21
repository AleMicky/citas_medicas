-- =============================================================================
-- Datos de ejemplo — Citas Médicas
-- Tablas: especialidades, pacientes, medicos, citas
-- (No incluye usuarios)
--
-- Uso (con MySQL en Docker y migraciones ya aplicadas):
--   docker compose exec -T mysql mysql -uroot -p12345678 --default-character-set=utf8mb4 citas_medicas < seed_data.sql
--
-- O desde el cliente mysql:
--   USE citas_medicas;
--   SOURCE /ruta/al/proyecto/seed_data.sql;
-- =============================================================================

USE citas_medicas;

SET NAMES utf8mb4;

SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE citas;
TRUNCATE TABLE medicos;
TRUNCATE TABLE pacientes;
TRUNCATE TABLE especialidades;

SET FOREIGN_KEY_CHECKS = 1;

-- -----------------------------------------------------------------------------
-- Especialidades
-- -----------------------------------------------------------------------------
INSERT INTO especialidades (id, nombre, descripcion, created_at, updated_at) VALUES
(1, 'Medicina General',     'Atención primaria y control de salud general',           NOW(), NOW()),
(2, 'Cardiología',          'Diagnóstico y tratamiento de enfermedades del corazón',  NOW(), NOW()),
(3, 'Pediatría',            'Atención médica para niños y adolescentes',              NOW(), NOW()),
(4, 'Dermatología',         'Tratamiento de piel, cabello y uñas',                    NOW(), NOW()),
(5, 'Traumatología',        'Lesiones óseas, musculares y articulares',               NOW(), NOW()),
(6, 'Ginecología',          'Salud reproductiva y ginecológica',                      NOW(), NOW());

-- -----------------------------------------------------------------------------
-- Pacientes
-- -----------------------------------------------------------------------------
INSERT INTO pacientes (id, nombre, ci, telefono, direccion, created_at, updated_at) VALUES
(1,  'María González',       '1234567',  '0981-111001', 'Av. España 1200, Asunción',        NOW(), NOW()),
(2,  'Carlos Ruiz',          '2345678',  '0982-222002', 'Calle Palma 450, Lambaré',         NOW(), NOW()),
(3,  'Ana Martínez',         '3456789',  '0983-333003', 'Ruta Mcal. López Km 12, Luque',    NOW(), NOW()),
(4,  'José Pereira',         '4567890',  '0984-444004', 'Av. Brasilia 890, Fernando',       NOW(), NOW()),
(5,  'Lucía Fernández',      '5678901',  '0985-555005', 'Calle Ygatimí 210, Asunción',      NOW(), NOW()),
(6,  'Roberto Silva',        '6789012',  '0986-666006', 'Av. Mariscal Estigarribia 55',     NOW(), NOW()),
(7,  'Patricia López',       '7890123',  '0987-777007', 'Barrio San Pablo, Capiatá',        NOW(), NOW()),
(8,  'Diego Benítez',        '8901234',  '0988-888008', 'Calle 14 de Mayo 330, San Lorenzo',NOW(), NOW()),
(9,  'Gabriela Acosta',      '9012345',  '0989-999009', 'Av. Eusebio Ayala 1800',           NOW(), NOW()),
(10, 'Miguel Torres',        '0123456',  '0990-000010', 'Ruta Transchaco 2200, Mariano',    NOW(), NOW()),
(11, 'Sofía Villalba',       '1122334',  '0991-111011', 'Calle Cerro Corá 780, Asunción',   NOW(), NOW()),
(12, 'Fernando Ríos',        '2233445',  '0992-222012', 'Av. General Santos 420, Ñemby',    NOW(), NOW()),
(13, 'Valentina Castro',     '3344556',  '0993-333013', 'Barrio Obrero, Asunción',          NOW(), NOW()),
(14, 'Andrés Morales',       '4455667',  '0994-444014', 'Calle Mcal. López 1500, Luque',    NOW(), NOW()),
(15, 'Camila Duarte',        '5566778',  '0995-555015', 'Av. Perú 600, Fernando de la Mora',NOW(), NOW());

-- -----------------------------------------------------------------------------
-- Médicos
-- -----------------------------------------------------------------------------
INSERT INTO medicos (id, nombre, telefono, especialidad_id, created_at, updated_at) VALUES
(1,  'Dr. Hugo Ramírez',        '021-500100', 1, NOW(), NOW()),
(2,  'Dra. Elena Vargas',       '021-500101', 1, NOW(), NOW()),
(3,  'Dr. Ricardo Méndez',      '021-500102', 2, NOW(), NOW()),
(4,  'Dra. Claudia Ortiz',      '021-500103', 2, NOW(), NOW()),
(5,  'Dra. Natalia Sosa',       '021-500104', 3, NOW(), NOW()),
(6,  'Dr. Pablo Giménez',       '021-500105', 3, NOW(), NOW()),
(7,  'Dra. Adriana Cabrera',    '021-500106', 4, NOW(), NOW()),
(8,  'Dr. Jorge Avalos',        '021-500107', 5, NOW(), NOW()),
(9,  'Dra. Mónica Barrios',     '021-500108', 5, NOW(), NOW()),
(10, 'Dra. Verónica Aguilera',  '021-500109', 6, NOW(), NOW());

-- -----------------------------------------------------------------------------
-- Citas (fechas variadas para reportes y distintos estados)
-- -----------------------------------------------------------------------------
INSERT INTO citas (id, fecha, estado, paciente_id, medico_id, created_at, updated_at) VALUES
-- 2025
(1,  '2025-01-10 09:00:00', 'Completada',  1,  1, NOW(), NOW()),
(2,  '2025-01-15 10:30:00', 'Completada',  2,  3, NOW(), NOW()),
(3,  '2025-02-05 11:00:00', 'Completada',  3,  5, NOW(), NOW()),
(4,  '2025-02-20 08:30:00', 'Cancelada',   4,  7, NOW(), NOW()),
(5,  '2025-03-12 15:00:00', 'Completada',  5,  2, NOW(), NOW()),
(6,  '2025-03-25 09:30:00', 'Completada',  6,  8, NOW(), NOW()),
(7,  '2025-04-08 14:00:00', 'Completada',  7,  10, NOW(), NOW()),
(8,  '2025-04-22 10:00:00', 'Completada',  8,  1, NOW(), NOW()),
(9,  '2025-05-03 16:30:00', 'Completada',  9,  4, NOW(), NOW()),
(10, '2025-05-18 09:00:00', 'Completada',  10, 6, NOW(), NOW()),
(11, '2025-06-01 11:30:00', 'Completada',  11, 3, NOW(), NOW()),
(12, '2025-06-14 08:00:00', 'Cancelada',   12, 9, NOW(), NOW()),
(13, '2025-07-07 13:00:00', 'Completada',  13, 5, NOW(), NOW()),
(14, '2025-08-19 10:30:00', 'Completada',  14, 7, NOW(), NOW()),
(15, '2025-09-02 09:30:00', 'Completada',  15, 2, NOW(), NOW()),
(16, '2025-09-20 15:30:00', 'Completada',  1,  8, NOW(), NOW()),
(17, '2025-10-11 08:30:00', 'Completada',  2,  10, NOW(), NOW()),
(18, '2025-11-05 12:00:00', 'Completada',  3,  1, NOW(), NOW()),
(19, '2025-11-28 09:00:00', 'Completada',  4,  3, NOW(), NOW()),
(20, '2025-12-15 14:30:00', 'Completada',  5,  6, NOW(), NOW()),
-- 2026 (recientes y próximas)
(21, '2026-01-08 10:00:00', 'Completada',  6,  4, NOW(), NOW()),
(22, '2026-02-14 11:00:00', 'Completada',  7,  5, NOW(), NOW()),
(23, '2026-03-03 09:30:00', 'Completada',  8,  7, NOW(), NOW()),
(24, '2026-03-20 16:00:00', 'Completada',  9,  9, NOW(), NOW()),
(25, '2026-04-02 08:00:00', 'Completada',  10, 1, NOW(), NOW()),
(26, '2026-04-10 13:30:00', 'Confirmada',  11, 3, NOW(), NOW()),
(27, '2026-04-15 10:00:00', 'Confirmada',  12, 8, NOW(), NOW()),
(28, '2026-04-22 09:00:00', 'Pendiente',   13, 2, NOW(), NOW()),
(29, '2026-05-05 11:30:00', 'Pendiente',   14, 10, NOW(), NOW()),
(30, '2026-05-12 15:00:00', 'Pendiente',   15, 5, NOW(), NOW()),
(31, '2026-05-20 08:30:00', 'Pendiente',   1,  7, NOW(), NOW()),
(32, '2026-05-25 14:00:00', 'Confirmada',  2,  6, NOW(), NOW());
