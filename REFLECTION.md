# REFLEXIÓN TÉCNICA: HACIA UN CÓDIGO MÁS LEGIBLE Y MANTENIBLE

## 1. Introducción

El propósito de esta actividad fue analizar y refactorizar una API REST desarrollada en Python con Flask y Flask-RESTful, inicialmente caracterizada por prácticas de programación que dificultaban su mantenimiento, reutilización y evolución.

El proyecto original concentraba diferentes responsabilidades dentro de los endpoints, repetía operaciones de acceso a los datos y presentaba inconsistencias en algunos procesos de autenticación y persistencia.

Para solucionar estos problemas se reorganizó la estructura del proyecto, separando las responsabilidades de los controladores, los servicios y el acceso a los datos. También se aplicaron los patrones de diseño Repository y Decorator, buscando mejorar la organización, legibilidad y mantenibilidad del código.

## 2. Análisis del código original e identificación de problemas

Durante la revisión del proyecto original se identificaron los siguientes problemas de diseño y code smells.

### 2.1. Responsabilidades múltiples en una misma clase

**Ubicación:** `utils/database_connection.py`

La clase `DatabaseConnection` administraba simultáneamente productos, categorías y favoritos, además de encargarse de leer y escribir directamente archivos JSON.

Esto concentraba diferentes responsabilidades en una sola clase y dificultaba modificar o mantener cada funcionalidad de manera independiente.

**Solución aplicada:** se separó el acceso a los datos de las reglas de negocio, incorporando un repositorio para la persistencia y servicios independientes para productos, categorías y favoritos.

### 2.2. Código duplicado en la persistencia

**Ubicación:** `utils/database_connection.py`

Los métodos encargados de agregar productos, categorías y favoritos repetían operaciones similares de lectura, modificación y escritura de archivos JSON.

Esta duplicación aumentaba el mantenimiento del código y podía provocar inconsistencias al modificar las operaciones de persistencia.

**Solución aplicada:** se centralizaron las operaciones comunes de lectura, escritura, incorporación y eliminación de registros en `repositories/json_repository.py`.

### 2.3. Duplicación de la validación de autenticación

**Ubicación:** `endpoints/products.py` y `endpoints/categories.py`, entre otros archivos.

La validación del token se encontraba repetida en diferentes endpoints. Esto dificultaba mantener un criterio uniforme de autenticación y generaba código redundante.

**Solución aplicada:** se creó `utils/auth_decorators.py`, que incorpora el decorador `@token_required` para reutilizar la validación del token en los métodos protegidos de los controladores.

### 2.4. Acoplamiento entre los endpoints y la persistencia

**Ubicación:** archivos de `endpoints/`.

Los endpoints originales realizaban directamente operaciones de acceso a los datos y también contenían lógica relacionada con las reglas del negocio y las respuestas HTTP.

Esta combinación dificultaba probar, modificar y ampliar las funcionalidades sin afectar otras partes del sistema.

**Solución aplicada:** se estableció una separación entre controladores, servicios y repositorios. Los controladores gestionan las solicitudes HTTP, los servicios contienen las reglas de negocio y el repositorio administra la persistencia JSON.

### 2.5. Modificación duplicada de las colecciones

**Ubicación:** `endpoints/products.py`, `endpoints/categories.py` y `utils/database_connection.py`.

Los métodos `get_products()` y `get_categories()` devolvían referencias a las listas internas almacenadas en memoria. Posteriormente, algunos endpoints modificaban esas listas directamente y también invocaban los métodos de incorporación de `DatabaseConnection`.

Como resultado, una misma operación podía agregar dos veces el mismo registro.

**Solución aplicada:** se centralizó la persistencia en el repositorio JSON. Los servicios consultan los datos y solicitan una única operación de incorporación, evitando la doble modificación que se producía en la implementación original.

### 2.6. Inconsistencias en la autenticación

**Ubicación:** `endpoints/auth.py` y `endpoints/products.py`.

El endpoint de autenticación generaba el token `abcd12345`, mientras que la validación de los productos comparaba el token recibido con `abcd1234`.

Esta diferencia impedía que el token generado mediante el inicio de sesión fuera aceptado por el endpoint de productos.

Además, el método `POST` de productos no aplicaba la misma validación de autenticación que el método `GET`.

**Solución aplicada:** se centralizó la autenticación en `services/auth_service.py` y se utilizó el decorador `@token_required` para proteger las operaciones correspondientes.

### 2.7. Gestión incompleta de favoritos

**Ubicación:** `endpoints/favorites.py` y `utils/database_connection.py`.

La implementación original intentaba trabajar con un archivo denominado `favorites.json`, que no existía en el proyecto. Sin embargo, los favoritos estaban contemplados dentro de `db.json`.

También se identificó una llamada al método `save_favorites()`, que no estaba implementado en `DatabaseConnection`, provocando un error durante la operación de eliminación.

**Solución aplicada:** se unificó la persistencia de favoritos con las demás colecciones de `db.json` mediante `JsonRepository`, y se implementaron las operaciones de consulta, incorporación y eliminación en `FavoriteService`.

### 2.8. Validaciones incorrectas en la gestión de categorías

**Ubicación:** `endpoints/categories.py`.

La implementación original comparaba nombres de categorías con objetos completos de la colección. Por ejemplo, intentaba comprobar si una cadena estaba contenida en una lista de diccionarios, lo que impedía detectar correctamente algunas categorías existentes.

También se identificaron inconsistencias en la lógica de eliminación.

**Solución aplicada:** se trasladaron las reglas de validación y eliminación a `CategoryService`, realizando comparaciones explícitas sobre el atributo `name`.

### 2.9. Generación de identificadores poco robusta

**Ubicación:** `endpoints/products.py` y `endpoints/categories.py`.

La generación de identificadores se basaba en la cantidad de elementos de la colección más uno (len(lista) + 1). Este mecanismo podía generar identificadores repetidos o inconsistentes cuando existían eliminaciones o registros duplicados.

Solución aplicada: los servicios ahora calculan el siguiente identificador tomando el valor máximo existente y sumándole uno.

### 2.10. Manejo limitado de errores y validaciones de entrada

**Ubicación:** diferentes archivos de endpoints/ y `utils/database_connection.py`.

La implementación original utilizaba mensajes impresos en consola para informar algunos errores de persistencia y no gestionaba de manera uniforme las entradas inválidas. Esto dificultaba proporcionar respuestas claras al cliente de la API.

Solución aplicada: se incorporaron validaciones en los controladores y servicios, así como respuestas HTTP con códigos de estado adecuados para situaciones como datos faltantes, registros duplicados, recursos inexistentes y errores de autenticación.

## 3. Patrones de diseño aplicados

Durante la refactorización se implementaron dos patrones de diseño: Repository y Decorator. La selección se realizó teniendo en cuenta los problemas identificados en el código original y buscando soluciones que permitieran reducir la duplicación, separar responsabilidades y facilitar el mantenimiento.

### 3.1. Patrón Repository

**Ubicación:** `repositories/json_repository.py`

**Problema que resuelve:**

En la implementación original, la clase `DatabaseConnection` concentraba las operaciones de lectura y escritura de diferentes colecciones del archivo JSON. Además, los endpoints dependían directamente de esta implementación, lo que generaba acoplamiento entre la lógica de las solicitudes HTTP y la persistencia de los datos.

**Implementación:**

Se creó la clase `JsonRepository`, encargada de centralizar las operaciones de acceso a los archivos JSON.

Sus principales métodos son:

- `_load_data()`: carga la información almacenada en el archivo JSON.
- `_save_data()`: guarda los cambios realizados.
- `get_all()`: obtiene los registros de una colección.
- `add()`: incorpora un nuevo elemento.
- `remove()`: elimina elementos según una condición determinada.

Los servicios `ProductService`, `CategoryService` y `FavoriteService` utilizan este repositorio para acceder a sus respectivas colecciones.

**Participantes del patrón:**

- `JsonRepository`: componente encargado de la persistencia.
- `ProductService`: administra las operaciones y reglas de negocio de productos.
- `CategoryService`: administra las operaciones y reglas de negocio de categorías.
- `FavoriteService`: administra las operaciones y reglas de negocio de favoritos.

**Beneficios y ventajas:**

- Centraliza el acceso y la manipulación de los datos.
- Reduce la duplicación de operaciones de persistencia.
- Disminuye el acoplamiento entre los servicios y las operaciones de almacenamiento.
- Facilita el mantenimiento y las modificaciones futuras.
- Permite proporcionar otra implementación de repositorio mediante inyección de dependencias, sin tener que reescribir las reglas de negocio de los servicios.

### 3.2. Patrón Decorator

**Ubicación:** `utils/auth_decorators.py`

**Problema que resuelve:**

En el proyecto original, la validación del token de autenticación estaba repetida en diferentes endpoints. Esta situación generaba duplicación de código y dificultaba mantener un comportamiento uniforme para las operaciones protegidas.

**Implementación:**

Se creó el decorador `token_required`, utilizando `functools.wraps` para conservar los metadatos de la función decorada.

Este decorador intercepta la ejecución del método, obtiene el token enviado en la cabecera `Authorization` y verifica su validez mediante `AuthService`.

Si el token no existe o no es válido, devuelve una respuesta HTTP 401. Si la validación es satisfactoria, permite continuar con la ejecución del método original.

Se aplicó a los métodos correspondientes de los controladores de productos, categorías y favoritos.

**Participantes del patrón:**

- `token_required`: decorador que incorpora el comportamiento adicional de autenticación.
- `AuthService`: componente que comprueba la validez del token.
- Métodos de los controladores: operaciones que reciben la protección adicional del decorador.

**Beneficios y ventajas:**

- Evita repetir la lógica de autenticación en diferentes controladores.
- Centraliza la validación del token.
- Permite agregar o retirar la protección de una operación mediante el uso del decorador.
- Mejora la legibilidad de los controladores.
- Facilita el mantenimiento de las reglas de autenticación sin modificar la lógica principal de cada operación.

## 4. Arquitectura resultante y principios SOLID

### 4.1. Organización de la arquitectura

La estructura del proyecto se reorganizó para separar las responsabilidades y facilitar la comprensión de cada componente.

La nueva organización es la siguiente:

```text
course_desing_patterns/
│
├── app.py
├── db.json
├── db_bck.json
│
├── controllers/
│   ├── auth_controller.py
│   ├── products_controller.py
│   ├── categories_controller.py
│   └── favorites_controller.py
│
├── services/
│   ├── auth_service.py
│   ├── product_service.py
│   ├── category_service.py
│   └── favorite_service.py
│
├── repositories/
│   └── json_repository.py
│
├── utils/
│   └── auth_decorators.py
│
├── models/
│
└── endpoints/
    └── Archivos originales conservados
```

La arquitectura se organiza en las siguientes capas:

- **Controllers:** reciben las solicitudes HTTP, validan los datos de entrada y construyen las respuestas de la API.
- **Services:** contienen las reglas de negocio y coordinan las operaciones de cada funcionalidad.
- **Repositories:** centralizan las operaciones de lectura, escritura, incorporación y eliminación de información en el archivo JSON.
- **Utils:** contiene funcionalidades reutilizables, como el decorador encargado de validar los tokens de autenticación.
- **App:** configura Flask y registra las rutas disponibles.

Los archivos originales de `endpoints/` se conservaron para mantener una referencia de la implementación inicial, mientras que las nuevas rutas utilizan los controladores de la arquitectura refactorizada.

### 4.2. Aplicación de principios SOLID

Durante la refactorización se tuvieron en cuenta los siguientes principios SOLID:

**Single Responsibility Principle (SRP) – Principio de responsabilidad única**

Se separaron las responsabilidades que anteriormente estaban concentradas en los endpoints y en `DatabaseConnection`.

Ahora los controladores gestionan las solicitudes HTTP, los servicios contienen las reglas de negocio y el repositorio se encarga del acceso a los datos.

**Open/Closed Principle (OCP) – Principio abierto/cerrado**

La separación de responsabilidades facilita extender el sistema sin modificar innecesariamente los componentes existentes.

Por ejemplo, el decorador `token_required` permite incorporar la validación de autenticación a nuevos métodos sin duplicar su implementación. Asimismo, el repositorio puede recibir diferentes implementaciones mediante la inyección de dependencias en los servicios.

**Dependency Inversion Principle (DIP) – Principio de inversión de dependencias**

Los servicios reciben el repositorio mediante su constructor, lo que permite proporcionar una implementación alternativa para las operaciones de persistencia.

Aunque actualmente utilizan `JsonRepository` como implementación predeterminada, esta estructura facilita sustituirlo por otro repositorio en futuras ampliaciones.

La aplicación de estos principios contribuye a una estructura más organizada, con responsabilidades mejor delimitadas y mayor facilidad para realizar modificaciones y pruebas.

## 5. Pruebas y resultados

Se realizaron pruebas de integración utilizando Postman para verificar el funcionamiento de la API después de la refactorización.

| Prueba | Resultado obtenido | Estado |
|---|---|---|
| Autenticación con credenciales correctas | Generación del token `abcd12345` | Correcto |
| Consulta de productos sin token | Respuesta HTTP 401 | Correcto |
| Consulta de productos con token | Respuesta HTTP 200 | Correcto |
| Consulta de un producto por ID | Se obtuvo el producto solicitado | Correcto |
| Filtrado de productos por categoría | Se obtuvieron los productos correspondientes | Correcto |
| Incorporación de un producto | Se creó Test Product con ID 24 | Correcto |
| Consulta posterior del producto | El producto apareció una sola vez | Correcto |
| Incorporación de categoría | Se creó electronics con ID 5 | Correcto |
| Incorporación de categoría duplicada | Se rechazó la operación | Correcto |
| Eliminación de categoría | Se confirmó la eliminación | Correcto |
| Incorporación de favorito | Se guardó el favorito en db.json | Correcto |
| Consulta de favoritos | Se recuperó el registro almacenado | Correcto |
| Incorporación de favorito duplicado | Se rechazó la operación | Correcto |
| Eliminación de favorito | Se confirmó la eliminación y la colección quedó vacía | Correcto |

Las pruebas permitieron comprobar que la nueva implementación resolvió problemas importantes de la versión original, especialmente la duplicación de registros, la inconsistencia en la autenticación y la persistencia de favoritos.

### 5.1. Observaciones sobre los datos originales

Durante las pruebas se identificaron registros duplicados que ya estaban presentes en el archivo `db.json` original, específicamente productos con los identificadores 21 y 23.

También se observó que algunos productos utilizaban la categoría `accessories`, aunque esta no estaba incluida en la colección de categorías.

Estas inconsistencias se conservaron como parte de los datos originales y no deben confundirse con errores generados por la refactorización.

## 6. Limitaciones y decisiones técnicas

La refactorización se desarrolló manteniendo el almacenamiento mediante archivos JSON para respetar la estructura inicial del proyecto y concentrar el trabajo en la mejora del diseño del software.

Se reconocen las siguientes limitaciones:

- Las credenciales y el token de autenticación permanecen definidos en el código. Esta solución se conserva únicamente con fines académicos y no representa un mecanismo de seguridad adecuado para producción.
- El proyecto no cuenta con una base de datos de usuarios que permita verificar su existencia al registrar favoritos.
- El repositorio JSON no incorpora mecanismos de control de concurrencia ni transacciones.
- No se desarrolló una batería automatizada de pruebas unitarias; las verificaciones realizadas fueron pruebas funcionales mediante Postman.
- No se implementó una interfaz gráfica, ya que el alcance de la actividad se centró en la estructura y el diseño de la API.

Estas decisiones permitieron mantener el alcance de la actividad y concentrar los esfuerzos en la aplicación de patrones de diseño, la separación de responsabilidades y la corrección de los problemas identificados.

## 7. Conclusiones y reflexión final

El desarrollo de esta actividad permitió comprender la importancia de identificar los problemas de diseño antes de comenzar una refactorización.

La implementación del patrón Repository permitió centralizar el acceso a los datos y reducir la duplicación de operaciones de persistencia. Por otra parte, el patrón Decorator permitió reutilizar la validación de autenticación sin repetir código en los diferentes controladores.

La separación entre controladores, servicios y repositorios mejoró la organización del proyecto y permitió establecer responsabilidades más claras.

Las pruebas realizadas con Postman demostraron mejoras funcionales respecto a la implementación original, especialmente en la autenticación, la incorporación de registros y la gestión de favoritos.

Como reflexión final, se reconoce que una refactorización no consiste únicamente en modificar la estructura del código, sino en comprender los problemas existentes, seleccionar soluciones apropiadas y comprobar que los cambios producen los resultados esperados.

El resultado es una implementación más organizada y mantenible, que constituye una base para futuras mejoras y ampliaciones.