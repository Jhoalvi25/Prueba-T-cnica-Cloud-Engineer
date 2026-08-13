# Prueba Técnica — Cloud Engineer (fuente de verdad)

> **IMPORTANTE:** Este archivo es la **fuente de verdad**. Ningún código,
> spec o documento derivado puede contradecirlo. Si existe una contradicción,
> este archivo tiene la máxima autoridad y se debe escalar, no resolver en
> silencio.

---

## Introducción

Esta prueba técnica corresponde a una posición de Cloud Engineer dentro de un
equipo de Gobierno de Nube.

La prueba está diseñada para evaluar habilidades en la creación y gestión de
entornos cloud seguros, eficientes y conformes con normativas, dentro de un
contexto multi-cloud que contempla AWS, GCP y OCI.

El objetivo es demostrar un enfoque práctico y estratégico hacia Cloud
Governance.

Tiempo estimado indicado por la prueba: 4–5 horas.

## Escenario general

Una unidad de negocio (BU) crítica para la organización desea lanzar una nueva
aplicación web global que gestionará Información de Identificación Personal
(PII) de clientes.

La aplicación también utilizará un modelo de Inteligencia Artificial
pre-entrenado, consumido como un API endpoint, para realizar análisis de
sentimiento sobre los comentarios de los usuarios.

La BU está considerando utilizar AWS o GCP.

Para las partes prácticas de la prueba se puede elegir una de estas
plataformas. Para esta implementación elegiremos **AWS**.

Aunque las tareas prácticas se realizarán sobre AWS, las respuestas
conceptuales de gobernanza deben considerar un enfoque multi-cloud que
contemple AWS, GCP y OCI.

El rol del equipo de Gobierno de Nube es asegurar que la iniciativa:

- se desarrolle de forma segura;
- cumpla las regulaciones aplicables;
- proteja adecuadamente la PII;
- controle y optimice los costos;
- tenga controles operativos adecuados;
- permita innovación sin introducir riesgos innecesarios.

---

## TAREA 1 — Estrategia de gobernanza y diseño

Tipo: respuesta escrita. Debe responderse de forma detallada.

### 1. Consideraciones de gobernanza clave

Describir los principales aspectos de gobernanza que deberían abordarse antes
de que la BU comience el desarrollo y despliegue.

La respuesta debe considerar como mínimo: **Seguridad, Cumplimiento, Costos,
Operaciones**. También debe describir los principales controles o procesos que
deberían implementarse.

El escenario involucra una aplicación global que procesa PII, por lo que deben
considerarse aspectos como:

- clasificación de datos;
- protección de PII;
- cifrado;
- gestión de secretos;
- seguridad de red;
- logging;
- auditoría;
- monitoreo;
- gestión de vulnerabilidades;
- control de acceso;
- segregación de ambientes;
- continuidad de negocio;
- recuperación ante desastres;
- residencia y ubicación de datos;
- requisitos regulatorios;
- gestión de cambios;
- gestión de excepciones;
- estándares y políticas cloud.

La estrategia conceptual debe poder aplicarse a AWS, GCP y OCI.

### 2. Estrategia IAM

Diseñar una estrategia IAM de alto nivel para el equipo de la BU que
desarrollará y administrará la aplicación. Debe asegurarse el principio de
mínimo privilegio. Considerar explícitamente roles para: **Developers,
Operators, el propio servicio/aplicación**.

La estrategia debe explicar cómo controlar el acceso a recursos cloud y cómo
separar las responsabilidades. Debe considerar, cuando sea apropiado:

- mínimo privilegio;
- RBAC;
- ABAC cuando aporte valor;
- MFA;
- SSO/federación;
- roles temporales;
- eliminación de credenciales estáticas;
- separación entre ambientes;
- acceso a producción;
- revisión periódica de permisos;
- logging/auditoría de actividades;
- segregación de funciones;
- identidad del workload/aplicación.

### 3. Optimización de costos — FinOps

Describir qué prácticas o recomendaciones de FinOps deberían aplicarse desde el
inicio del proyecto para garantizar una gestión eficiente de costos. Considerar
como mínimo:

- tagging/labels;
- asignación de costos;
- ownership;
- budgets;
- alertas;
- dashboards;
- rightsizing;
- autoscaling;
- lifecycle policies;
- eliminación de recursos innecesarios;
- selección adecuada de servicios;
- compromisos/reservas cuando exista consumo estable;
- monitoreo del costo de servicios de IA;
- métricas de costo por unidad de negocio.

La estrategia debe considerar costos tanto de infraestructura como del consumo
del endpoint de IA.

### 4. Gobernanza del modelo de IA

El escenario utiliza un modelo de IA pre-entrenado consumido mediante un API
endpoint para realizar análisis de sentimiento.

Identificar **dos preocupaciones principales** de gobernanza relacionadas
específicamente con el uso del modelo. Las preocupaciones pueden estar
relacionadas con:

- seguridad del endpoint;
- protección de PII;
- datos enviados al proveedor;
- retención de datos;
- ubicación del procesamiento;
- utilización de datos para entrenamiento;
- accesos;
- autenticación;
- cambios de modelo;
- cambios de proveedor;
- versionamiento;
- sesgos;
- calidad del modelo;
- disponibilidad;
- dependencia del proveedor;
- cumplimiento normativo.

### 5. Mitigación de riesgos de IA

Para las dos preocupaciones identificadas, proponer medidas concretas de
mitigación. Las medidas pueden incluir:

- minimización de datos;
- anonimización;
- pseudonimización;
- masking/redaction de PII;
- DLP;
- cifrado;
- TLS;
- autenticación;
- autorización;
- API Gateway;
- rate limiting;
- gestión de secretos;
- allowlists;
- logging;
- monitoreo;
- contratos/DPA;
- revisión de retención de datos;
- restricciones sobre entrenamiento con datos del cliente;
- versionamiento del modelo;
- evaluación del modelo;
- pruebas de calidad;
- evaluación de sesgo;
- proceso formal de cambio;
- fallback;
- monitoreo de comportamiento;
- evaluación periódica del proveedor.

### 6. Integración DevSecOps

Explicar cómo aconsejar a la BU para integrar seguridad en el pipeline de
CI/CD. Mencionar **al menos tres puntos clave**, herramientas o prácticas.

La estrategia puede considerar:

- SAST;
- SCA/dependency scanning;
- secret scanning;
- IaC scanning;
- container scanning cuando aplique;
- DAST cuando aplique;
- security gates;
- policy-as-code;
- revisión de código;
- análisis de vulnerabilidades;
- pruebas automatizadas;
- validación de Terraform;
- monitoreo runtime;
- gestión de vulnerabilidades;
- separación de ambientes;
- despliegues controlados.

La respuesta debe demostrar **Security by Design** y no limitarse a realizar
controles después del despliegue.

---

## TAREA 2 — Implementación práctica de IaC

Tipo: entrega de código Terraform. Plataforma elegida: **AWS**.

Objetivo: provisionar mediante Terraform un recurso de almacenamiento de
objetos seguro que cumpla requisitos de gobernanza. Para AWS se utilizará
**Amazon S3**.

### Requisito 1 — Encriptación

La encriptación en reposo debe estar habilitada. Debe utilizar claves
gestionadas por el proveedor cloud.

Para AWS, utilizar una estrategia de server-side encryption administrada por
AWS/provider que cumpla explícitamente este requisito.

**No es obligatorio utilizar una Customer Managed KMS Key.**

### Requisito 2 — Versionamiento

El versionamiento de objetos debe estar habilitado. El bucket S3 debe tener
**Versioning activado**.

### Requisito 3 — Acceso privado

El almacenamiento debe ser privado por defecto. Para S3 esto debe incluir los
controles apropiados para impedir exposición pública accidental. La solución
debe implementar los mecanismos de S3 adecuados para **bloquear el acceso
público**.

### Requisito 4 — Tagging

El bucket debe tener los siguientes tags obligatorios:

```
Environment       = Production
ProjectName       = [NombreDeLaAppDelEscenario]
DataClassification = PII
Owner             = [NombreDeLaBU]
```

Los valores entre corchetes pueden modelarse como **variables Terraform** para
evitar hardcoding.

### Bonus opcional — Resource policy

Como mejora opcional, implementar una política de recurso del bucket que
restrinja el acceso desde:

- una **VPC/VPC Endpoint específico**;

o:

- un **rango de IP definido**.

Si se implementa esta funcionalidad:

- evitar hardcoding innecesario;
- utilizar variables cuando corresponda;
- documentar claramente el supuesto;
- evitar políticas que bloqueen accidentalmente el acceso legítimo;
- explicar la decisión de diseño.

### Requisitos de calidad de IaC

La solución Terraform debe:

- ser clara;
- ser mantenible;
- evitar hardcoding innecesario;
- no contener credenciales;
- utilizar variables cuando corresponda;
- utilizar versiones apropiadas del provider;
- incluir outputs útiles cuando tengan sentido;
- poder validarse localmente;
- incluir documentación suficiente;
- ser adecuada para una prueba técnica de Cloud Engineer.

No crear infraestructura innecesaria. No utilizar módulos complejos si no
aportan valor.

**No ejecutar `terraform apply` sobre infraestructura real sin autorización
explícita.**

Como validaciones locales se deben considerar: `terraform fmt`, `terraform
validate`, `terraform plan`.

**No inventar resultados de comandos que no hayan sido ejecutados.**

---

## TAREA 3 — Script de automatización para auditoría

Tipo: entrega de código Python. SDK: **Boto3**. Plataforma: **AWS**.

Objetivo: crear un script de auditoría de gobernanza para S3. El script debe
conectarse a AWS y auditar recursos de almacenamiento de objetos.

### 1. Conexión a AWS

El script debe utilizar Boto3 y mecanismos seguros de autenticación. No incluir:

- access keys hardcodeadas;
- secret keys hardcodeadas;
- credenciales dentro del código;
- secretos dentro del repositorio.

Debe aprovechar la **AWS credential provider chain** de Boto3. El README debe
explicar opciones como:

- AWS CLI/profile;
- environment variables;
- IAM Role;
- credenciales temporales.

Para entornos productivos se debe priorizar **IAM Role/federación** sobre
credenciales estáticas.

### 2. Listado de recursos

El script debe listar todos los recursos de almacenamiento de objetos
correspondientes a la plataforma seleccionada. Para AWS: listar todos los S3
buckets accesibles por la identidad utilizada.

### 3. Región

El script debe auditar los recursos correspondientes a una **región
específica**. La región puede estar codificada o, preferiblemente, configurada
mediante argumento CLI o variable de entorno.

Ejemplo deseado:

```bash
python audit_s3.py --region us-east-1
```

S3 es un servicio global, pero cada bucket está asociado a una región. Por lo
tanto, el script debe:

1. listar los buckets;
2. obtener la región de cada bucket;
3. normalizar correctamente la respuesta de la API;
4. filtrar los buckets de la región objetivo;
5. auditar únicamente esos buckets.

Debe considerar correctamente casos como:

- `us-east-1`;
- otras regiones;
- respuestas `None` de `get_bucket_location`;
- valores específicos devueltos por S3.

**No asumir que todos los buckets pertenecen a la región objetivo.**

### 4. Verificación de versionamiento

Para cada bucket de la región objetivo, verificar si el versionamiento está
habilitado. Debe diferenciar claramente entre:

- Versioning habilitado;
- Versioning no habilitado;
- error al obtener el estado.

Un recurso que no pueda auditarse por falta de permisos **NO debe ser
presentado como compliant**.

### 5. Verificación de encriptación

Para cada bucket de la región objetivo, verificar si existe default encryption
configurada a nivel del bucket. Debe diferenciar entre:

- default encryption habilitada;
- default encryption no habilitada;
- error al obtener la configuración.

No asumir compliance cuando la API no pueda ser consultada.

### 6. Informe

El script debe imprimir un informe que liste:

A. Recursos que cumplen ambos requisitos (versionamiento habilitado +
   encriptación por defecto habilitada).

B. Recursos que NO tienen versionamiento habilitado.

C. Recursos que NO tienen encriptación por defecto habilitada.

El informe debe ser claro y fácil de leer. Puede utilizar categorías como:

```
COMPLIANT
WITHOUT VERSIONING
WITHOUT ENCRYPTION
AUDIT ERROR
```

### 7. Manejo de errores

El script debe manejar razonablemente errores como:

- AccessDenied;
- NoSuchBucket;
- errores de API;
- errores de red;
- falta de permisos;
- configuración inesperada.

No ocultar errores importantes. No convertir automáticamente errores de
auditoría en "compliant".

### 8. Calidad del script

El código debe:

- ser Python 3;
- utilizar Boto3;
- ser claro;
- ser mantenible;
- evitar sobreingeniería;
- separar responsabilidades cuando sea útil;
- tener una función `main()`;
- permitir configuración de región;
- utilizar logging o mensajes claros cuando corresponda;
- no contener secretos.

Puede utilizar dataclasses o type hints si mejoran la claridad, pero no son
obligatorios.

### 9. README

El README de la Tarea 3 debe explicar:

- requisitos;
- versión de Python;
- instalación de dependencias;
- configuración de credenciales;
- permisos IAM necesarios;
- configuración de región;
- ejecución;
- ejemplo de ejecución;
- ejemplo del formato del informe.

**No inventar resultados reales de AWS.**

---

## Relación entre las tres tareas

La solución debe presentar una narrativa técnica coherente:

```
Governance Policy
        ↓
Preventive Controls
        ↓
Infrastructure as Code
        ↓
Detective Controls
        ↓
Automated Audit
        ↓
Continuous Improvement
```

TAREA 1 define los principios y controles. TAREA 2 demuestra cómo algunos
controles se implementan preventivamente mediante Terraform. TAREA 3 demuestra
cómo algunos controles pueden auditarse automáticamente mediante Python/Boto3.

La solución debe mantener consistencia entre las tres tareas. Ejemplo: si
Tarea 1 establece que el almacenamiento con PII debe tener versionamiento y
encryption, Tarea 2 debe implementarlo y Tarea 3 debe poder detectarlo.

---

## AI Engineering requirements

La implementación de la prueba debe utilizar principios de:

- Context Engineering
- Harness Engineering
- Loop Engineering
- Agentic Engineering
- Automated Validation

El sistema de trabajo debe proporcionar:

1. Contexto estructurado.
2. Criterios de aceptación explícitos.
3. Validaciones deterministas.
4. Revisiones automáticas.
5. Loops de corrección controlados.
6. Límites claros de autonomía.
7. Human-in-the-loop para decisiones de riesgo.

El agente no debe considerar una tarea terminada simplemente porque generó
archivos. La definición de DONE debe requerir:

- requisitos cubiertos;
- validaciones ejecutadas;
- revisión de seguridad;
- revisión contra el enunciado;
- documentación consistente;
- ausencia de errores CRITICAL/HIGH conocidos.

---

## Restricciones generales

No:

- inventar requisitos;
- inventar resultados de ejecución;
- inventar credenciales;
- almacenar secretos;
- ejecutar acciones destructivas;
- ejecutar `terraform apply` sin autorización;
- crear recursos AWS reales sin autorización;
- introducir dependencias innecesarias;
- sobreingenierizar la solución;
- utilizar agentes adicionales únicamente por apariencia;
- marcar PASS si una validación obligatoria falla.

La prueba debe seguir siendo comprensible para un entrevistador. La
automatización y AI Engineering deben complementar la solución de Cloud
Engineering, no ocultarla.

---

## Definition of Done

La prueba se considera terminada cuando:

**TASK 1:**
- todas las preguntas están respondidas;
- la estrategia es técnicamente coherente;
- considera AWS/GCP/OCI;
- cubre Security, Compliance, FinOps, IAM, AI Governance y DevSecOps.

**TASK 2:**
- Terraform cumple todos los requisitos obligatorios;
- Terraform es válido;
- no contiene secretos;
- los tags son correctos;
- el bucket es privado;
- versioning está configurado;
- encryption está configurada;
- el bonus está implementado únicamente si es seguro y aporta valor.

**TASK 3:**
- Python/Boto3 funciona conceptualmente;
- obtiene correctamente regiones;
- audita versioning;
- audita default encryption;
- genera el informe solicitado;
- maneja errores;
- no utiliza credenciales hardcodeadas.

**PROYECTO COMPLETO:**
- documentación coherente;
- contexto estructurado;
- harness funcional;
- loops controlados;
- validaciones reproducibles;
- seguridad revisada;
- no existen errores críticos conocidos.

---

## Resultado esperado

El resultado final debe demostrar que el candidato puede:

- diseñar una estrategia de Cloud Governance;
- traducir políticas a controles técnicos;
- implementar infraestructura mediante IaC;
- automatizar auditorías;
- aplicar seguridad desde el diseño;
- manejar IAM y mínimo privilegio;
- considerar FinOps;
- gobernar el uso de IA;
- integrar DevSecOps;
- utilizar AI Engineering para acelerar y controlar el desarrollo;
- construir sistemas reproducibles y verificables;
- trabajar con mínima intervención manual sin perder control sobre decisiones
  críticas.

La plataforma práctica será AWS.
