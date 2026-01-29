# Inmoser Service Order Management (Odoo 18)

Este módulo gestiona el ciclo de vida completo de las Órdenes de Servicio técnico, optimizado para **Odoo 18** y diseñado para integrarse con la **Contabilidad Mexicana (OCA l10n_mx)**.

## 🛠 Especificaciones Técnicas
- **Base Core:** Odoo 18.0 (Parcheado desde rama 17).
- **Dependencias OCA:** Compatible con `l10n_mx_edi` (CFDI 4.0) y `account`.
- **Motor de Reportes:** QWeb PDF con soporte para firmas digitales/manuales.
- **Seguridad:** Multi-compañía nativa con aislamiento de datos por `company_id`.

## 📦 Instalación y Dependencias

### Requisitos de Sistema
Es necesario instalar la librería de Python para la generación de códigos QR de equipos:
\`\`\`bash
pip install qrcode
\`\`\`

### Dependencias de Módulos
Este módulo requiere los siguientes addons instalados:
1. `base`, `mail`, `portal` (Core)
2. `hr` (Gestión de técnicos)
3. `stock` (Refacciones e inventario técnico)
4. `account` (Integración para facturación mexicana OCA)

## 🇲🇽 Configuración para México (SAT)
Para que las órdenes de servicio sean facturables bajo la normativa del SAT:
1. **Tipos de Servicio:** En `Service > Configuration > Service Types`, asigne la **Tarifa por Hora**.
2. **Productos:** En los productos tipo "Mano de Obra" o "Refacciones", asegúrese de llenar el campo `Código SAT` (ej. `73152100` para mantenimiento).
3. **Impuestos:** El módulo heredará los impuestos configurados en la ficha del producto según la localización OCA.

## 👥 Roles de Usuario
| Rol | Descripción | Permisos Clave |
|---|---|---|
| **Manager** | Director de Servicios | Configuración total, auditoría de logs y reportes financieros. |
| **Technician** | Personal de Campo | Acceso a sus órdenes asignadas, registro de diagnóstico y tiempos. |
| **Portal** | Cliente Final | Consulta de estado de orden y descarga de reportes vía web. |

## 🚀 Flujo de Trabajo (Workflow)
1. **Draft:** Creación de la solicitud.
2. **Confirmed:** Revisión administrativa.
3. **Assigned:** Se vincula a un empleado marcado como "Técnico".
4. **In Progress:** Registro de tiempos (`start_date`).
5. **Done:** Cierre de orden, cálculo automático de importes y liberación de token de portal.

---
**Desarrollado por:** INMOSER
**Versión:** 18.0.1.0.1 (Refactorizada para compatibilidad OCA 2026)
