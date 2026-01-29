# Checklist de Instalación - Inmoser Service Order

## ✅ PRE-INSTALACIÓN
- [ ] Odoo 18 Community Edition funcionando
- [ ] Dependencias instaladas: base, mail, portal, hr, product, project, stock, account, web
- [ ] Backup de base de datos tomado

## 📁 CONFIGURACIÓN
- [ ] Módulo copiado a: /ruta/a/tu/addons_path/inmoser_service_order/
- [ ] Permisos de archivos: 755 para directorios, 644 para archivos
- [ ] Addons_path actualizado en odoo.conf si es necesario

## 🔄 INSTALACIÓN
- [ ] Servidor Odoo reiniciado
- [ ] Lista de módulos actualizada (Apps → Update Apps List)
- [ ] Buscar "Inmoser - Gestión de Órdenes de Servicio"
- [ ] Instalar módulo

## 🔧 POST-INSTALACIÓN
- [ ] Verificar que aparezca menú "Service"
- [ ] Configurar tipos de servicio (Service → Configuration → Service Types)
- [ ] Registrar equipos (Service → Configuration → Equipment)
- [ ] Configurar técnicos (Employees → marcar como técnico)
- [ ] Asignar grupos de seguridad a usuarios

## 🧪 PRUEBAS BÁSICAS
- [ ] Crear orden de servicio
- [ ] Asignar técnico
- [ ] Cambiar estados (Draft → Confirmed → Assigned → In Progress → Done)
- [ ] Probar portal cliente (/my/service-orders)
- [ ] Verificar reportes

## 📊 VERIFICACIÓN
- [ ] Permisos funcionan correctamente
- [ ] Secuencias se generan automáticamente
- [ ] Notificaciones por email funcionan
- [ ] Portal muestra órdenes correctamente

## 🆘 SOPORTE
Problemas comunes:
1. Módulo no aparece: Verificar addons_path y permisos
2. Errores de dependencia: Instalar módulos faltantes
3. Permisos denegados: Asignar grupos correctos
4. Portal no funciona: Verificar configuración de portal en Odoo
