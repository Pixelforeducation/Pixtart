"""Curso de Sistemas Operativos listo para «Importar curso generado con tu LLM».

Parte de la conversión verificada de la página de estudio del autor
(`backend/app/ejemplo/curso_sistemas_operativos.json`: 35 conceptos, 200 preguntas con la clave
comprobada) y la completa con lo que pide `harness/courses/THEORY.md` y que la página no trae en
texto: diagramas de cajas y flechas con los mismos números que los pasos (en la página eran SVG)
y analogías con dónde se rompen. Las preguntas no se tocan.

Uso: python3 scripts/curso_so_harness.py [salida.json]   (por defecto cursos/sistemas-operativos.json)
"""

import copy
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = RAIZ / "backend/app/ejemplo/curso_sistemas_operativos.json"
SALIDA = RAIZ / "cursos/sistemas-operativos.json"

# id → (diagrama, analogía). Renglones de ≤ 46 caracteres para que el diagrama quepa en el panel.
EXTRA: dict[str, tuple[str, str]] = {
    # ---------------- Linux ----------------
    "c-linux-cfs": (
        """      árbol rojo-negro (clave = vruntime)
                 [7]
                /   \\
             [5]     [9]
             /
   1 ──▶  [3]   ← más a la izquierda (puntero)
           │
   2  corre: vruntime 3 → 6 (ejemplo)
      (crece más rápido si nice es alto)
           │
   3  ya no es el menor → se reinserta, O(log n)
                 [6] entre [5] y [7]
           │
   4  ahora el más a la izquierda es [5] → 1""",
        """Fila de un juego ↔ árbol de vruntime
Quien ha jugado menos pasa primero ↔ el nodo más a la izquierda
Tiempo jugado ↔ vruntime
Un jugador "VIP" juega más por turno ↔ peso por nice
Se rompe: en la fila nadie se reordena en O(log n); el árbol sí y lo hace con rotaciones.""",
    ),
    "c-linux-rbt-insercion": (
        """1  insertar N como en BST y pintarlo ROJO
   │
2  ¿N es raíz? → negro, fin (I0)
   ¿padre P negro? → fin (I1)
   │ P rojo: mira al tío U
   ├── 3  U rojo (I2): P,U → negro; G → rojo
   │       N := G y vuelve a 2
   └── U negro:
       4  zigzag (I3): rota en P → queda en línea
       5  en línea (I4): P negro, G rojo, rota en G

Ejemplo PP#L4b: insertar 20 bajo 18
   [10]N            [18]N
      \\             /    \\
      [18]R   ⇒  [10]R  [20]R
         \\
         [20]R     (tío NIL = negro, en línea → I4)""",
        """Repartir invitados en mesas ↔ árbol
Nadie con dos "rojos" juntos ↔ un rojo no tiene hijo rojo
Mismo número de "negros" por pasillo ↔ altura negra igual
Repintar mesas antes de mover gente ↔ I2 se arregla sin rotar
Se rompe: en las mesas no hay "rotaciones"; en el árbol rotar conserva el orden de BST.""",
    ),
    "c-linux-rbt-borrado": (
        """1  paso 0: z = nodo a borrar
   2 hijos → y := sucesor; copia clave en z
   │
2  y rojo → quitar (R1)
   y negro con hijo → hijo sube, negro (R2)
   y raíz sin hijos → árbol vacío (R3)
   │
3  y negro sin hijos (R4) → x = NIL, Δ = −1
   │
4  D0: x raíz → fin.  D1: S rojo → rota en P
5  D2: S,C,F negros → S rojo
       P rojo → P negro, fin (D2a)
       P negro → x := P, vuelve a 4 (D2b)
6  D3: C rojo, F negro → rota en S → D4
   D4: F rojo → S=color(P), P,F negro, rota en P

Ejemplo PP#L4a: borrar 3
   [10]R              [10]N
   /    \\     ⇒          \\
 [3]N  [18]N            [18]R   (R4 → D2a)""",
        """Pasillos con el mismo número de guardias ↔ altura negra
Se va un guardia negro ↔ déficit Δ = −1 en x
Pedirle uno al hermano ↔ pintar S de rojo (D2)
Si el padre era rojo, se vuelve guardia ↔ D2a
Se rompe: los guardias no "suben" el faltante al abuelo; en D2b el déficit sí sube.""",
    ),
    "c-linux-bss": (
        """direcciones altas
 ┌────────────────────┐
 │ Stack  ↓       │ 4 marco por llamada (p)
 │      …         │
 │ Heap   ↑       │ 3 malloc → brk/mmap (*p)
 ├────────────────┤
 │ BSS (ceros)    │ 2 static int k = 0;
 │ Data           │ 1 int contador = 5;
 │ Text (solo lec)│ 1 el código, compartible
 └────────────────────┘
direcciones bajas
 1 exec lee el encabezado y mapea Text y Data
 2 el tamaño del BSS viene en el encabezado""",
        """Una casa nueva ↔ espacio de direcciones
Planos impresos, iguales para todos ↔ Text (compartible)
Muebles que traes de la tienda ↔ Data (valores del archivo)
Cuartos vacíos que solo se anotan ↔ BSS (ceros, no ocupa en el archivo)
Bodega que crece cuando compras ↔ Heap
Pila de platos por cada tarea ↔ Stack
Se rompe: en la casa los cuartos vacíos ocupan espacio; el BSS no ocupa nada en el ejecutable.""",
    ),
    "c-linux-buddy": (
        """1  piden 8 marcos → 2^3 → free_area[3] vacía
2  dividir hasta llegar a 8:
   [               64               ]
   [       32       ][   32 libre   ]
   [  16   ][16 lib.][   32 libre   ]
   [ 8 ][ 8][16 lib.][   32 libre   ]
     ▲    ▲
  asignado buddy (queda libre en free_area[3])
3  al liberar el 8: ¿buddy libre? → fusiona
   8+8 → 16 → 16+16 → 32 → 32+32 → 64
   (nunca con un vecino de otro padre)
4  slab toma marcos del buddy → objetos""",
        """Barra de chocolate que se parte a la mitad ↔ bloque de 2^k marcos
Partes la mitad hasta tener tu trozo ↔ división hasta 2^k
Solo pegas un trozo con su gemelo original ↔ fusión con el buddy
Se rompe: el chocolate no se vuelve a pegar; en el buddy la fusión reconstruye bloques grandes.""",
    ),
    "c-linux-journaling": (
        """1  syscall → JBD agrupa i-nodo, bitmap,
   bloque en una transacción → JOURNAL
      ┌──────────┐   2   ┌──────────┐   3
      │ journal  │ ────▶ │  disco   │ ────▶ libera
      │ (circul.)│       │ (en su   │       la entrada
      └──────────┘       │  lugar)  │
            ▲            └──────────┘
            │ 4 caída → al montar se reproducen
            │   las transacciones completas
            └── (otra caída: otra vez desde el
                 inicio → por eso idempotentes)""",
        """Libreta de pendientes antes de mover muebles ↔ journal
Anotar todo el cambio antes de hacerlo ↔ transacción en el log
Si te interrumpen, relees la libreta y terminas ↔ replay al montar
Repetir "pon la silla en la cocina" no hace daño ↔ idempotencia
Se rompe: "sube la silla un piso" no se puede repetir; por eso el journal guarda operaciones idempotentes.""",
    ),
    # ---------------- Windows ----------------
    "c-win-capas": (
        """modo usuario
  app → Win32 ReadFile → ntdll NtReadFile
                     │ 1 trampa a modo kernel
modo kernel          ▼
  ┌──────── executive ────────┐
  │ 2 I/O Mgr · Object Mgr ·  │   3 drivers:
  │   Security · Memory Mgr   │──▶ filtros → NTFS →
  └───────────────────────────┘   volumen → miniport
  ┌────────── kernel ─────────┐
  │ 4 threads, interrupciones │
  └───────────────────────────┘
  ┌─────────── HAL ───────────┐
  └───────────────────────────┘
  hardware   (HAL no abstrae dispositivos ni MMU)""",
        """Un restaurante ↔ Windows
Mesero que toma la orden ↔ Win32/ntdll
Gerencia (caja, seguridad, inventario) ↔ executive
Cocinero que organiza turnos ↔ kernel
Adaptadores de enchufe de la cocina ↔ HAL
Proveedores especializados ↔ drivers
Se rompe: el gerente no pasa por el adaptador; en Windows todo acceso al hardware común pasa por el HAL.""",
    ),
    "c-win-dpcapc": (
        """IRQL
alto │ 1 ISR: lo mínimo, encola DPC
     │        │
DPC  │ 2 DPC: termina la E/S, datos a búfer
     │        del kernel (no sabe qué proceso)
     │        │ 3 encola APC al hilo que pidió
APC  │ 4 APC en el espacio del hilo:
     │        copia al búfer del usuario
     ▼        │
pasivo  el hilo sigue en modo usuario
5 dispatcher objects (evento, mutex, semáforo,
  thread, timer): al señalarse despiertan hilos""",
        """Paquetería ↔ lectura de disco
Timbre: firmas rápido y sigues ↔ ISR
Clasificar el paquete en la bodega ↔ DPC (sin saber de quién es el depto)
Llevarlo a la puerta del dueño cuando está en casa ↔ APC
Se rompe: el repartidor puede tocar cualquier puerta; el DPC no puede escribir en memoria de usuario.""",
    ),
    "c-win-prioridades": (
        """31 ┐
   │ tiempo real (16–31)   Realtime base 24
16 ┘
15 ┐  techo de los boosts
   │ variable (1–15)       High 13
   │                       Above normal 10
   │                       Normal 8
   │                       Below normal 6
 1 ┘                       Idle 4
 0    thread de página cero
1 SetPriorityClass → clase del proceso
2 prioridad relativa del thread (−2 … +2, …)
3 base = clase + relativa  (8 + 2 = 10)
4 boost temporal (disco +1, teclado +6,
  sonido +8), nunca por encima de 15""",
        """Fila de un hospital ↔ prioridades
Tipo de área (urgencias, consulta) ↔ clase del proceso
Ajuste del médico dentro del área ↔ prioridad relativa
Pase rápido temporal por un dolor agudo ↔ boost
Se rompe: un paciente puede pasar a urgencias; un boost nunca cruza al rango de tiempo real (≤ 15).""",
    ),
    "c-win-scheduler": (
        """1 evento: bloqueo, señal, fin de quantum,
  fin de E/S o de espera (vía DPC)
        │
2 revisa listas 31 → 0
   31 [ ]
   …
   12 [T1]─[T2]─[T3]   ◀ primera con threads
   …
3 corre T1 un quantum
4 quantum agotado → T1 al final: T2,T3,T1
5 llega T9 (prio 14) → desaloja a T1
6 ninguno listo → idle""",
        """Mostrador con filas por prioridad ↔ 32 listas
Atiendes siempre la fila más alta con gente ↔ 31 → 0
Cada uno tiene un turno de 5 min y se forma al final ↔ quantum y round-robin
Un VIP llega y lo atiendes ya ↔ expropiación
Se rompe: en el mostrador no hay boosts; en Windows la prioridad actual sube y baja.""",
    ),
    "c-win-vad": (
        """1 VirtualAlloc → NtAllocateVirtualMemory
2 Memory Manager crea VAD:
   [0x1000–0x5000 | ceros | RW]  (árbol balanceado)
3 tabla de páginas vacía, nada en RAM
        │
4 el proceso toca 0x2000 → MMU: PTE inválida
        │ fallo de página
5 ¿hay VAD para 0x2000?
   ├─ no → violación de acceso → excepción
   └─ 6 sí → lee de donde dice el VAD,
          da un marco, llena la PTE,
          repite la instrucción""",
        """Reservar mesa en un restaurante ↔ VAD
La reserva existe aunque la mesa no esté puesta ↔ VAD sin PTE ni marco
Llegas y ponen la mesa en ese momento ↔ fallo de página que llena la PTE
Llegar sin reserva ↔ violación de acceso
Se rompe: el restaurante te sienta igual si hay lugar; Windows no da memoria fuera de un VAD.""",
    ),
    "c-win-workingset": (
        """1 cada segundo despierta el WS manager
        │
   ¿cuánta memoria libre?
   ├─ 2 mucha → apaga bits A, calcula edades
   ├─ 3 poca  → no crecer; al fallar, reemplaza
   │           la página más vieja del proceso
   └─ 4 nada  → recorta working sets: primero los
               que más se pasan del máximo, las
               páginas más viejas
               5 primero prioridad 0–7
                     │
6 limpia → standby    sucia → modified
  (no se pierden todavía)""",
        """Tu escritorio ↔ working set
Revisar cada mañana qué papeles no tocaste ↔ bits A y edad
Si se llena, guardas lo más viejo en un cajón ↔ recorte a standby/modified
El cajón sigue a la mano ↔ fallo suave
Se rompe: el escritorio no comparte cajones con otros; las listas de marcos son de todo el sistema.""",
    ),
    "c-win-listas": (
        """             ┌──────────────┐
   ┌─────────│ working set  │◀──────────┐
   │ 1 limpia└──────────────┘ 1 sucia   │ 3 fallo
   ▼                │                   │   suave
 standby ◀──2 escribe── modified ───────┤ (sin E/S)
   │   ▲  (modified page writer)        │
   │   └────────────────────────────────┘
   │ 5 se reusa el más viejo
   ▼
 free ──4 hilo de página cero──▶ zeroed
   ▲ procesos que terminan           │
                                     ▼ 5 fallo duro
                              marco nuevo + lectura""",
        """Ropa ↔ marcos
En uso ↔ working set
Canasta de ropa limpia aún sin guardar ↔ standby
Canasta de ropa sucia ↔ modified
Lavadora ↔ modified page writer
Cajón vacío y planchado ↔ zeroed
Se rompe: la ropa de la canasta no "regresa" sola; una página en standby vuelve al working set con un fallo suave.""",
    ),
    "c-win-procesos": (
        """1 Job: cuotas comunes (app de la Store)
 └─ 2 Proceso: espacio de direcciones,
      │         handles, token
      ├─ 3 Thread: CPU, stack usuario + kernel
      │    └─ 4 Fibers: cambio cooperativo
      │             (el kernel no las ve)
      └─ 3 Thread
5 Thread pool: threads reutilizables para
  tareas pequeñas (Windows decide cuántos)""",
        """Una empresa ↔ jerarquía de ejecución
Corporativo con presupuesto común ↔ job
Oficina con su llave y archivo ↔ proceso
Empleado con agenda propia ↔ thread
Tareas que el empleado alterna por su cuenta ↔ fibers
Bolsa de trabajo temporal ↔ thread pool
Se rompe: un empleado puede renunciar al corporativo; un proceso que entra a un job ya no sale.""",
    ),
    "c-win-espacio64": (
        """ 0x0000…0000 ┌──────────────┐
             │ 64 KB vacíos │◀ 1 p = NULL; p->campo
             ├──────────────┤
             │ usuario      │
             │      …       │
             │ kernel       │
             ├──────────────┤
             │ 64 KB vacíos │◀ 4 p = −1
 0xFFFF…FFFF └──────────────┘
2 MMU: PTE inválida → fallo de página
3 sin VAD → violación de acceso → excepción
  (sin manejar: el proceso termina)""",
        """Zona acordonada en la entrada del estacionamiento ↔ primeros 64 KB
Quien entra sin boleto choca con la reja ↔ puntero NULL → excepción
Se rompe: la reja se ve; en memoria solo te enteras al fallar.""",
    ),
    "c-win-cache": (
        """1 ReadFile(archivo, posición)
        │
2 Cache Manager mapea la VISTA de 256 KB
   [ … | vista 256 KB que contiene la pos. | … ]
        │
3 copia vista → búfer de la app
   página ausente → fallo → Memory Manager
   lee el disco (el caché ni se entera)
4 read-ahead: secuencial → trae lo que sigue
5 write-behind: escribe sucias después
   FlushFileBuffers → escribir ya""",
        """Ventanilla de biblioteca ↔ Cache Manager
Mesa con 256 KB de páginas abiertas ↔ vista mapeada
El bibliotecario trae el libro si no está ↔ Memory Manager resuelve el fallo
Te adelanta el siguiente tomo ↔ read-ahead
Devuelve los libros al estante más tarde ↔ write-behind
Se rompe: en la biblioteca el que atiende sabe qué falta; el Cache Manager ni se entera del fallo.""",
    ),
    "c-win-mft": (
        """1 abrir archivo → n.º de registro en la MFT
2 leer el registro de 1 KB
 ┌ registro 37 (pequeño) ───────────┐
 │ info │ nombre │ DATOS AQUÍ        │ 3 residente:
 └──────────────────────────────────┘   sin más lecturas
 ┌ registro 102 (grande) ───────────┐
 │ info │ nombre │ runs:             │ 4 no residente
 │   (20, 4) (64, 2) (80, 3)        │
 └──────┬──────────┬────────┬───────┘
        ▼          ▼        ▼
     bloques    bloques   bloques   (3 tramos)
     20–23      64–65     80–82""",
        """Ficha de un archivo en un archivero ↔ registro de la MFT
Una nota corta escrita en la ficha ↔ datos residentes
La ficha dice "cajas 20–23, 64–65, 80–82" ↔ runs
Se rompe: una ficha puede pegarse a otra sin límite; en NTFS se usan registros de extensión.""",
    ),
    "c-win-runs": (
        """1 contiguo     → 1 run:  (20, 8)
2 fragmentado  → varios: (20,4)(64,2)(80,3)
3 no caben en el registro:
   registro base 102 ──▶ extensión 105
                      └─▶ extensión 108
4 directorio pequeño: entradas en su registro
  directorio grande:  árbol B+ alfabético
              [ m ]
             /     \\
       [c  g]       [r  w]""",
        """Dirección de un pedido ↔ run
Todo en una bodega ↔ 1 run
Repartido en varias bodegas ↔ varios runs
Hoja de direcciones extra grapada ↔ registros de extensión
Se rompe: un pedido no se ordena por nombre; un directorio grande sí (árbol B+).""",
    ),
    "c-win-energia": (
        """1 hibernación:  RAM ──▶ disco, apagar
                 al arrancar BootMgr detecta
                 → WinResume restaura
2 standby:      RAM con energía, resto apagado
                 → despierta casi al instante
3 connected standby: RAM + red selectiva
                 WNS entrega avisos puntuales
                 (no despierta con cualquier paquete)""",
        "",
    ),
    "c-win-codigo": (
        """1 millones de líneas (█ = 2 M)
  NT 3   ██ 3
  NT 4   ████████ 16
  2000   ███████████████ 30
  XP     █████████████████████████ 50
  Vista  ███████████████████████████████████ 70
2 después sigue creciendo (sin cifra oficial
  para Windows 11)""",
        "",
    ),
    # ---------------- Virtualización ----------------
    "c-vm-trap": (
        """1 sensible ⊆ privilegiada?  en x86: NO
2 kernel invitado (ring 1/3):
   PUSHF → limpia IF en la pila → POPF
        │
3 CPU desprivilegiada: ignora IF en silencio
   (sin trap)
        │
4 el VMM no se entera → sigue inyectando
  interrupciones → sección crítica rota
        │
5 VMware: DBT reescribe el bloque
   POPF ──▶ código que actualiza la CPU virtual""",
        """Árbitro que solo actúa si suena el silbato ↔ trap-and-emulate
Jugada ilegal que no hace sonar el silbato ↔ POPF desprivilegiado
Revisar la jugada antes de que se juegue ↔ DBT
Se rompe: el árbitro ve la cancha; el VMM solo ve lo que provoca trap o lo que reescribe.""",
    ),
    "c-vm-dbt": (
        """1 antes de reanudar: revisa CPU virtual
  (privilegio, IOPL/IF, modo, segmentación)
        │
   ¿ring 3 virtual, modo protegido, sin I/O?
   ├─ sí → 2 EJECUCIÓN DIRECTA en la CPU real
   │        (lo privilegiado hace trap)
   └─ no → 3 DBT (ring 0 virtual, I/O, modo real)
            4 bloque básico: copia lo inocuo,
              reemplaza lo sensible
            5 caché de traducciones (ring 1,
              VMM en los 4 MB superiores)
6 syscall del invitado: directo → DBT → directo""",
        """Intérprete en una junta ↔ VMM
Partes que todos entienden se dejan pasar ↔ ejecución directa / instrucciones inocuas
Frases delicadas se traducen antes ↔ instrucciones sensibles reescritas
Glosario de frases ya traducidas ↔ caché de traducciones
Se rompe: el intérprete traduce en vivo cada vez; la DBT reutiliza el bloque traducido.""",
    ),
    "c-vm-hosted": (
        """  MUNDO DEL HOST            MUNDO DEL VMM
 ┌───────────────┐        ┌───────────────┐
 │ 1 VMX (usuario)│       │ apps invitadas│
 │  disco = archivo│      │ SO invitado   │
 ├───────┊───────┤        ├───────────────┤
 │ 2 VMware driver│◀═════▶│ 3 VMM         │
 │  kernel del host│ world │ CPU, memoria, │
 └───────────────┘ switch │ DBT, traps    │
                          └───────────────┘
4 I/O: invitado → VMM atrapa → world switch →
  driver → VMX read() → vuelta → interrupción
  virtual al invitado""",
        """Embajada en otro país ↔ VMM
Personal local que hace trámites ↔ VMX (servicios del host)
Valija diplomática ↔ driver + world switch
Se rompe: la embajada y el país coexisten; en la CPU solo uno de los dos mundos corre a la vez.""",
    ),
    "c-vm-world": (
        """dispositivo ── IRQ ──▶ 1 CPU en el mundo del VMM
                        (IDT del VMM)
                              │ 2 manejador del VMM
                              ▼   (no tiene drivers)
                      3 world switch: guarda
                        invitado+VMM, carga host
                              ▼
                      4 driver de VMware
                        reenvía la interrupción
                              ▼
                      5 handler del host
                        (para él, VMX se interrumpió)
                              ▼
                      6 VMX corre → driver →
                        world switch → VMM
                        reanuda al invitado""",
        """Llamada a una casa donde vive otra familia de visita ↔ interrupción en el mundo del VMM
Los visitantes no saben atender ↔ el VMM no tiene drivers
Llaman al dueño de casa ↔ world switch al host
Se rompe: el dueño y la visita pueden estar a la vez; la CPU cambia completa de mundo.""",
    ),
    "c-vm-overcommit": (
        """1 RAM física 16 GB  <  VMs 3×8 = 24 GB
        │
   presión de memoria
   baja   ─▶ 2 page sharing (fondo)
   media  ─▶ 3 ballooning (el invitado elige)
   alta   ─▶ 4 hypervisor swapping
              (ESX elige a ciegas → swap)
5 shares + idle memory tax: a quién quitar
  primero (memoria inactiva, menor prioridad)""",
        """Aerolínea que vende más boletos que asientos ↔ overcommit
Casi nunca vuelan todos ↔ cada VM usa solo su working set
Pedir voluntarios a cambio de un vale ↔ ballooning
Bajar pasajeros a la fuerza ↔ hypervisor swapping
Se rompe: un pasajero bajado no vuela; una página en swap sigue siendo de la VM y vuelve al tocarla.""",
    ),
    "c-vm-balloon": (
        """      ESX
 1 meta │ "reserva 1 GB"
        ▼
 ┌─── VM A ────────────┐          ┌── VM B ──┐
 │ 2 balloon driver     │          │          │
 │   reserva y fija     │          │          │
 │   páginas  (◯ globo) │          │          │
 │ 3 SO invitado suelta │  4 PPN   │          │
 │   caché / pagina     │ ──ESX──▶ │ + marcos │
 └──────────────────────┘          └──────────┘
 5 baja la presión → desinflar → A recupera""",
        """Globo dentro de una caja ↔ balloon driver en la VM
El globo se infla y empuja lo que sobra ↔ el invitado libera con su política
El espacio que ocupa el globo se presta a otra caja ↔ ESX da los marcos a otra VM
Se rompe: un globo real no "sabe" qué empuja; el invitado decide qué soltar (por eso es mejor que el swapping).""",
    ),
    "c-vm-sharing": (
        """ VM1 página X        VM2 página Y
       │                   │
 1 hash(X)=h1        1 hash(Y)=h1
       └──── 2 tabla hash global ────┘
                 │ coincide
 3 comparar contenido completo (colisión?)
                 │ iguales
 4  VM1 ┐
        ├──▶ un marco, SOLO LECTURA (libera el otro)
    VM2 ┘
 5 VM2 escribe → fallo → copy-on-write
        → copia privada para VM2""",
        """Biblioteca compartida ↔ marco único
Dos personas piden el mismo libro y comparten el ejemplar ↔ páginas idénticas en un marco
Si uno quiere subrayar, le das su propia copia ↔ copy-on-write
Se rompe: dos libros con la misma portada pueden ser distintos; por eso se compara todo tras el hash.""",
    ),
    # ---------------- Docker y Kubernetes ----------------
    "c-k8s-vmcont": (
        """     1 VMs                       2 contenedores
 ┌─────┐┌─────┐┌─────┐      ┌────┐┌────┐┌────┐
 │ app ││ app ││ app │      │app ││app ││app │
 │ SO* ││ SO* ││ SO* │      └────┘└────┘└────┘
 └─────┘└─────┘└─────┘      ┌──────────────────┐
 ┌───── hipervisor ─────┐   │ runtime (containerd)│
 └──────────────────────┘   ├──────────────────┤
 ┌──── SO host / HW ────┐   │ kernel host* (1) │
 └──────────────────────┘   └──────────────────┘
 * = un kernel por VM        * = un kernel para todos
3 contenedor: arranca rápido, menos RAM/disco
4 macOS/Windows: VM ligera aporta el kernel Linux""",
        """Casas separadas ↔ VMs (cada una con sus cimientos = kernel)
Departamentos de un edificio ↔ contenedores (comparten cimientos)
Se rompe: los departamentos tienen paredes físicas; los contenedores solo "no se ven" gracias a namespaces.""",
    ),
    "c-k8s-ns": (
        """1 docker run → dockerd → containerd
   → clone/unshare con namespaces nuevos
 host:  /  ── home ── juan ── recetas ── pastel.txt
                   └─ pepe            ▲
 2 mount:  el proceso ve recetas como "/"
 3 PID:    adentro PID 1 │ en el host PID 4021
 4 net:    su propia IP y su puerto 80
 5 UTS/IPC/user: hostname, IPC, root ≠ root
 6 cgroups: cuánto usa  │ namespaces: qué ve""",
        """Anteojeras de un caballo ↔ namespaces
Ve solo su carril, aunque el hipódromo siga ahí ↔ el proceso ve un subárbol como raíz
La cantidad de comida que le dan ↔ cgroups
Se rompe: el caballo sabe que hay otros; el contenedor ni siquiera ve otros procesos.""",
    ),
    "c-k8s-control": (
        """          CONTROL PLANE
 kubectl ─1─▶ ┌────────────┐ ◀──▶ etcd
              │ API server │      (solo él)
              └────────────┘
     2 controller ▲   ▲ 3 scheduler
       (3 Pods)   │   │  (asigna nodo)
                  │   │
      ┌───────────┴───┴────────────┐
   WORKER 1                     WORKER 2
   4 kubelet → runtime → Pods   kubelet → Pods
   5 kube-proxy (Service)       kube-proxy
6 muere un nodo → controller ve 2/3 → crea 1""",
        """Termostato ↔ bucle de reconciliación
Temperatura deseada ↔ réplicas deseadas
Temperatura real ↔ Pods existentes
Prender la calefacción hasta igualar ↔ crear Pods hasta 3
Se rompe: el termostato tiene un solo sensor; en Kubernetes muchos controladores observan vía el API server.""",
    ),
    "c-k8s-raft": (
        """1 roles           timeout          mayoría
   follower ─────────▶ candidate ─────────▶ leader
      ▲  2 latidos         │ 3 term+1,           │
      └────────────────────┘   RequestVote       │
      ◀── 6 ve un term mayor ────────────────────┘
4 replicar entrada e7:
   L  [e7] ──▶ F1 [e7] ✓
          ──▶ F2 [e7] ✓
          ──▶ F3 (lento)
          ──▶ F4 (caído)
5 L + F1 + F2 = 3 de 5 → COMMITTED → aplica""",
        """Grupo que decide por mayoría ↔ cluster Raft
Un coordinador que avisa "sigo aquí" ↔ heartbeats del líder
Si deja de avisar, alguien se postula ↔ elección por timeout
Un acuerdo vale cuando la mayoría lo anota ↔ commit con quórum
Se rompe: en un grupo dos personas pueden hablar a la vez; en Raft hay a lo más un líder por term.""",
    ),
    "c-k8s-avail": (
        """1 kubelet → probes (HTTP, TCP, comando)
   ├─ 2 liveness falla  → reiniciar contenedor
   └─ 3 readiness falla → fuera del Service
                          (no se reinicia)
4 muere un Pod/nodo → ReplicaSet crea otro
                     → scheduler: nodo sano
5 cliente → Service (IP y nombre fijos)
            ├─▶ Pod A (listo)
            ├─▶ Pod B (listo)
            └─✗ Pod C (no listo)   kube-proxy
6 pico: autoescalado agrega Pods; readiness
  evita mandarles tráfico antes de tiempo""",
        """Restaurante con meseros ↔ Pods detrás de un Service
Gerente que pregunta "¿estás vivo?" ↔ liveness (si no, lo reemplaza)
"¿Puedes atender mesas?" ↔ readiness (si no, no le asignan mesas)
Recepción que reparte clientes ↔ Service + kube-proxy
Se rompe: un mesero cansado sigue en la nómina; un Pod que falla liveness se reinicia.""",
    ),
    "c-k8s-workloads": (
        """1 web     → Deployment  → ReplicaSet
            [web-x7f][web-a2k][web-p9q]
            cae uno → cualquiera nuevo
2 base de datos → StatefulSet
            [db-0]─vol-0  [db-1]─vol-1
            cae db-1 → vuelve db-1 con vol-1
3 reportes → CronJob ─(hora)─▶ Job ─▶ termina
   (DaemonSet: un Pod por nodo)""",
        """Personal de una empresa ↔ tipos de workload
Cajeros intercambiables ↔ Deployment
Gerentes con su oficina y su archivo ↔ StatefulSet
Auditor que viene cada mes y se va ↔ CronJob
Un guardia en cada sucursal ↔ DaemonSet
Se rompe: un gerente nuevo no es el mismo; en un StatefulSet el Pod recreado sí conserva nombre y volumen.""",
    ),
    "c-k8s-layers": (
        """Dockerfile                   capas
 FROM ubuntu        ─1─▶ [ubuntu base      ] RO
 RUN apt install …  ─1─▶ [+ paquetes       ] RO
 CMD ["app"]        ─1─▶ (metadatos)
 2 imagen = hash sha256:… (capas en caché)
 3 docker run       ───▶ [capa escribible  ] RW
 4 dos contenedores de la misma imagen:
   [RW c1]   [RW c2]
      └──┬──────┘
    [capas RO compartidas]
   borrar c1 → se pierde su RW (salvo volumen)""",
        """Plantilla impresa ↔ imagen
Hojas de acetato encima ↔ capas
La hoja donde escribe cada alumno ↔ capa escribible del contenedor
Se rompe: el acetato se ve encima; en Docker el FS une las capas y el contenedor ve un solo árbol.""",
    ),
    "c-k8s-tee": (
        """ nodo / proveedor (no confiable)
 ┌────────────────────────────────┐
 │  1 TEE: memoria cifrada        │
 │  ┌──────────────────────┐      │
 │  │ código + datos       │      │
 │  └──────────┬───────────┘      │
 └─────────────┼──────────────────┘
          2 atestación: "este código,
            este hardware" (firma)
               ▼
          dueño verifica ──▶ entrega claves
3 SGX · TDX · SEV-SNP · TrustZone
4 Kubernetes: CoCo + Kata (Pod en micro-VM)
5 multi-cloud, edge, Secrets (base64 ≠ cifrado)""",
        """Caja fuerte dentro de un hotel ↔ TEE
El hotel (proveedor) no tiene la combinación ↔ memoria cifrada por la CPU
Certificado del fabricante de la caja ↔ atestación
Solo entonces guardas tus joyas ↔ entregar claves tras verificar
Se rompe: una caja fuerte se puede robar entera; un TEE protege lo que corre, no la disponibilidad.""",
    ),
}


def construir() -> dict:
    curso = copy.deepcopy(json.loads(BASE.read_text(encoding="utf-8")))
    vistos = set()
    for seccion in curso["secciones"]:
        for c in seccion["teoria"]:
            diagrama, analogia = EXTRA[c["id"]]
            c["diagrama"] = diagrama.strip("\n")
            c["analogia"] = analogia
            vistos.add(c["id"])
    faltan = set(EXTRA) - vistos
    if faltan:
        raise SystemExit(f"conceptos que ya no están en la base: {sorted(faltan)}")
    return curso


def main() -> None:
    salida = Path(sys.argv[1]) if len(sys.argv) > 1 else SALIDA
    curso = construir()
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(curso, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n = sum(len(n["preguntas"]) for s in curso["secciones"] for n in s["niveles"])
    t = sum(len(s["teoria"]) for s in curso["secciones"])
    print(f"{salida}: {len(curso['secciones'])} secciones, {t} conceptos, {n} preguntas")


if __name__ == "__main__":
    main()
