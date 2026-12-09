/* Catálogo editorial orientativo. No contiene precios, stock ni FPS garantizados. */
const CATALOG = (() => {
  const rows = (s) => s.trim().split('\n').map(x => x.trim()).filter(Boolean);
  const mk = (section, list, parse) => rows(list).map((line, i) => ({ id: `${section}-${String(i+1).padStart(2,'0')}`, section, ...parse(line) }));
  const simple = (section, list, extra = {}) => mk(section, list, line => ({name: line, ...extra}));
  const pcs = mk('pcs', `
Ofimática esencial · Ryzen 3 / gráficos integrados
Ofimática esencial · Intel Core i3 / gráficos integrados
Estudio silencioso · Ryzen 5 / 16 GB
Estudio y teletrabajo · Core i5 / 16 GB
Oficina multitarea · Ryzen 5 / 32 GB
Oficina compacta · Mini PC Ryzen 5
Oficina compacta · Mini PC Core i5
Edición fotográfica básica · Ryzen 5 / RTX 3050
Edición fotográfica · Core i5 / RTX 4060
Creación equilibrada · Ryzen 7 / RTX 4060 Ti
Gaming 1080p económico · Ryzen 5 / RX 7600
Gaming 1080p equilibrado · Core i5 / RTX 5060
Gaming 1080p competitivo · Ryzen 5 X3D / RTX 5060 Ti
Gaming 1440p equilibrado · Ryzen 5 / RX 9060 XT
Gaming 1440p equilibrado · Core i5 / RTX 5070
Gaming 1440p alto · Ryzen 7 / RX 9070
Gaming 1440p alto · Ryzen 7 / RTX 5070 Ti
Gaming 1440p y streaming · Ryzen 7 / RTX 5070 Ti
Gaming 4K de entrada · Ryzen 7 / RX 9070 XT
Gaming 4K equilibrado · Ryzen 7 / RTX 5080
Gaming 4K alto · Ryzen 7 X3D / RX 9070 XT
Gaming 4K ray tracing · Ryzen 7 X3D / RTX 5080
Gaming entusiasta · Ryzen 9 / RTX 5090
Gaming entusiasta silencioso · Core Ultra 9 / RTX 5090
Creación 3D profesional · Ryzen 9 / RTX 5090
Edición de vídeo 4K · Core Ultra 7 / RTX 5070 Ti
Edición de vídeo 8K · Ryzen 9 / RTX 5080
Workstation CAD · Ryzen 9 / RTX PRO
Workstation renderizado · Threadripper / RTX PRO
PC compacto gaming · Ryzen 7 / RTX 5070
`, line => {
    const [name, spec = 'Configuración orientativa'] = line.split(' · ');
    const parts = spec.split(' / ');
    const profile = parts[0];
    const gpu = parts.find(x => /RTX|RX |gráficos integrados/i.test(x)) || 'No especificada; depende de la configuración';
    return {name, search: `PC sobremesa ${spec}`, profile, gpu, ideal: name.includes('4K') ? '4K (según juego y ajustes)' : name.includes('1440p') ? '1440p (según juego y ajustes)' : name.includes('1080p') ? '1080p (según juego y ajustes)' : 'Oficina/creación; depende del software', note: `Referencia: ${spec}. Configuración conceptual, no una SKU ni un equipo concreto. Verifica componentes, fuente, refrigeración, memoria y sistema operativo en la ficha del vendedor.`};
  });
  const gpuRaw = `
GeForce RTX 5090 Founders Edition|32 GB GDDR7|4K / creación profesional|RTX 50|Rendimiento tope de gama; DLSS|Precio y consumo elevados
GeForce RTX 5080 Founders Edition|16 GB GDDR7|4K / 1440p alto|RTX 50|Rendimiento alto; DLSS|16 GB pueden limitar cargas futuras
GeForce RTX 5070 Ti|16 GB GDDR7|1440p alto / 4K|RTX 50|Buen margen de VRAM|Coste superior a gama media
GeForce RTX 5070 Founders Edition|12 GB GDDR7|1440p|RTX 50|Eficiente para 1440p|12 GB no son ideales para toda carga 4K
GeForce RTX 5060 Ti 16GB|16 GB GDDR7|1080p alto / 1440p|RTX 50|VRAM generosa para su clase|El rendimiento depende del juego y modelo
GeForce RTX 5060 Ti 8GB|8 GB GDDR7|1080p|RTX 50|Funciones actuales de NVIDIA|8 GB restringen texturas/RT exigentes
GeForce RTX 5060|8 GB GDDR7|1080p|RTX 50|Gama de entrada actual|VRAM ajustada para juegos pesados
GeForce RTX 5050|8 GB GDDR6|1080p básico|RTX 50|Opción de entrada|Comprueba fecha, disponibilidad y especificación regional
Gigabyte GeForce RTX 5070 Ti Gaming OC|16 GB GDDR7|1440p alto / 4K|RTX 50|Buen margen de memoria|Precio varía por ensamblador
ASUS Dual GeForce RTX 5060 Ti 16GB|16 GB GDDR7|1080p alto / 1440p|RTX 50|Diseño compacto de dos ventiladores|Revisa largo y conectores
PowerColor Radeon RX 9070 XT Red Devil|16 GB GDDR6|1440p alto / 4K|RX 9000|16 GB; buen rasterizado|Ray tracing y software dependen del título
Sapphire Pulse Radeon RX 9070 XT|16 GB GDDR6|1440p alto / 4K|RX 9000|Refrigeración de fabricante conocido|Ocupa espacio; comprueba fuente
AMD Radeon RX 9070|16 GB GDDR6|1440p|RX 9000|16 GB de VRAM|Rendimiento cambia con ajustes y juego
AMD Radeon RX 9060 XT 16GB|16 GB GDDR6|1080p alto / 1440p|RX 9000|Capacidad de memoria amplia|No implica FPS altos en todo juego
AMD Radeon RX 9060 XT 8GB|8 GB GDDR6|1080p|RX 9000|Alternativa de entrada|VRAM ajustada para texturas exigentes
XFX Speedster Radeon RX 7900 XTX|24 GB GDDR6|4K / creación|RX 7000|Gran memoria y ancho de banda|Consumo y tamaño elevados
Sapphire Pulse Radeon RX 7900 XT|20 GB GDDR6|4K / 1440p alto|RX 7000|VRAM abundante|Generación anterior; compara precio/garantía
PowerColor Radeon RX 7900 GRE|16 GB GDDR6|1440p|RX 7000|16 GB para texturas|Stock y precio pueden variar
Gigabyte Radeon RX 7800 XT Gaming OC|16 GB GDDR6|1440p|RX 7000|Buena capacidad de VRAM|Ray tracing depende del título
Sapphire Pulse Radeon RX 7700 XT|12 GB GDDR6|1440p medio/alto|RX 7000|Adecuada para 1440p ajustado|Menos VRAM que modelos superiores
ASUS Dual Radeon RX 7600 XT|16 GB GDDR6|1080p / 1440p ligero|RX 7000|16 GB en gama media|Capacidad no equivale a potencia de cálculo
MSI Radeon RX 7600 Mech 2X|8 GB GDDR6|1080p|RX 7000|Consumo moderado|8 GB limitan algunos juegos actuales
Intel Arc B580 Limited Edition|12 GB GDDR6|1080p / 1440p|Intel Arc B|12 GB; buen valor si precio acompaña|Rendimiento requiere soporte/driver adecuado
Intel Arc B570|10 GB GDDR6|1080p|Intel Arc B|Memoria competitiva en entrada|Comprueba compatibilidad por juego
Intel Arc Pro B60|24 GB GDDR6|Creación / workstation|Intel Arc Pro|Memoria para tareas profesionales|No es una tarjeta gaming de FPS garantizados
Intel Arc Pro B50|16 GB GDDR6|Workstation compacta|Intel Arc Pro|VRAM para flujos profesionales|Verifica aplicaciones certificadas
NVIDIA RTX PRO 6000 Blackwell Workstation Edition|96 GB GDDR7 ECC|Workstation / IA / render|RTX PRO|Memoria profesional de gran capacidad|Coste profesional; no compra gaming típica
NVIDIA RTX PRO 5000 Blackwell|48 GB GDDR7 ECC|Workstation / render|RTX PRO|VRAM ECC para cargas profesionales|Rendimiento gaming no es el objetivo
NVIDIA RTX A4000|16 GB GDDR6 ECC|CAD / workstation|RTX A|Formato profesional y ECC|Generación anterior; comprueba soporte y stock
NVIDIA RTX A2000 12GB|12 GB GDDR6 ECC|Workstation compacta|RTX A|Bajo perfil en algunas versiones|No confundir con GPU gaming equivalente
`;
  const gpus = mk('gpus', gpuRaw, line => { const [name,vram,ideal,family,pros,cons] = line.split('|'); return {name,vram,ideal,family,pros,cons,games:'CS2 y Valorant (carga ligera); títulos AAA según resolución, ajustes y prueba independiente',note:'Orientación por gama, no garantía de FPS. Comprueba la ficha exacta del ensamblador, la fuente y benchmarks recientes del juego.'}; });
  const monitors = simple('monitors', `
Dell UltraSharp U2723QE · IPS Black 27 pulgadas 4K · productividad
Dell UltraSharp U3223QE · IPS Black 32 pulgadas 4K · productividad
ASUS ProArt PA279CRV · IPS 27 pulgadas 4K · diseño
BenQ PD2705U · IPS 27 pulgadas 4K · diseño
LG 27UP850N-W · IPS 27 pulgadas 4K · oficina
Samsung ViewFinity S8 32 pulgadas 4K · oficina
ASUS ProArt PA278CV · IPS 27 pulgadas QHD · diseño
BenQ PD2706QN · QHD · diseño y productividad
Dell P2723DE · QHD · oficina
Dell P2425H · Full HD · oficina
LG 27GP850-B · Nano IPS QHD 165 Hz · gaming
LG 27GR83Q-B · QHD 240 Hz · gaming
Gigabyte M27Q X · QHD 240 Hz · gaming
MSI MAG 274QRF QD E2 · QHD 180 Hz · gaming
Dell Alienware AW2725DF · QD-OLED QHD 360 Hz · eSports
MSI MPG 271QRX QD-OLED · QHD 360 Hz · gaming
ASUS ROG Swift OLED PG27AQDM · OLED QHD 240 Hz · gaming
Samsung Odyssey OLED G6 G60SD · QHD 360 Hz · gaming
LG UltraGear 27GS95QE-B · OLED QHD 240 Hz · gaming
ASUS ROG Swift OLED PG32UCDM · QD-OLED 4K 240 Hz · gaming
MSI MPG 321URX QD-OLED · 4K 240 Hz · gaming
Samsung Odyssey OLED G8 G80SD · OLED 4K 240 Hz · gaming
LG UltraGear 32GS95UE-B · OLED Dual-Mode 4K/Full HD · gaming
ASUS ROG Swift PG32UCDP · OLED Dual-Mode · gaming
AOC Q27G3XMN · Mini LED QHD 180 Hz · gaming
Gigabyte M32U · IPS 4K 144 Hz · gaming y productividad
Gigabyte M28U · IPS 4K 144 Hz · gaming
AOC 24G2SPU · IPS Full HD 165 Hz · gaming
BenQ ZOWIE XL2566K · TN Full HD 360 Hz · eSports
ASUS ROG Swift Pro PG248QP · Full HD 540 Hz · eSports
`);
  const peripherals = simple('peripherals', `
Logitech G Pro X TKL · teclado mecánico gaming
Keychron K8 Pro · teclado mecánico inalámbrico
Logitech G915 X · teclado mecánico low-profile
SteelSeries Apex Pro TKL Gen 3 · teclado Hall Effect
Wooting 80HE · teclado Hall Effect competitivo
Corsair K70 RGB TKL · teclado mecánico
Logitech MX Keys S · teclado productividad
Logitech G Pro X Superlight 2 · ratón ultraligero
Razer Viper V3 Pro · ratón esports inalámbrico
Logitech G502 X Lightspeed · ratón gaming versátil
SteelSeries Aerox 5 Wireless · ratón ligero
Razer DeathAdder V3 Pro · ratón ergonómico gaming
Logitech MX Master 3S · ratón productividad
Endgame Gear XM2we · ratón inalámbrico gaming
SteelSeries Arctis Nova 7 · auriculares inalámbricos
Logitech G Pro X 2 Lightspeed · auriculares gaming
HyperX Cloud III Wireless · auriculares inalámbricos
Razer BlackShark V2 Pro · auriculares esports
Sony INZONE H9 · auriculares gaming inalámbricos
Beyerdynamic MMX 300 Pro · auriculares con cable
Elgato Wave:3 · micrófono USB
Shure MV7+ · micrófono USB/XLR
HyperX QuadCast 2 · micrófono USB
Razer Seiren V3 Mini · micrófono compacto
Logitech Brio 4K · webcam UHD
Elgato Facecam MK.2 · webcam streaming
OBSBOT Tiny 2 Lite · webcam con seguimiento
Logitech MX Mechanical Mini · teclado compacto de oficina
Logitech Lift Vertical · ratón ergonómico vertical
Logitech Ergo K860 · teclado ergonómico dividido
`);
  const chairs = simple('chairs', `
Secretlab TITAN Evo · gaming tipo racing
Corsair TC100 Relaxed · gaming tipo racing
Razer Iskur V2 · gaming con soporte lumbar
Noblechairs HERO · gaming tipo racing
Noblechairs EPIC · gaming tipo racing
DXRacer Formula Series · gaming tipo racing
AndaSeat Kaiser 3 · gaming tipo racing
AndaSeat T-Pro 2 · gaming tipo racing
noblechairs LEGEND · gaming tipo racing
ThunderX3 CORE · gaming ergonómica
IKEA MATCHSPEL · gaming económica
IKEA STYRSPEL · gaming transpirable
IKEA JÄRVFJÄLLET · oficina ergonómica
IKEA MARKUS · oficina de malla
Herman Miller Aeron · oficina de malla premium
Herman Miller Embody · oficina ergonómica premium
Steelcase Gesture · oficina ergonómica premium
Steelcase Leap · oficina ergonómica
Steelcase Series 2 · oficina ergonómica
Haworth Fern · oficina ergonómica
Haworth Zody Classic · oficina de malla
Haworth Soji · oficina de malla
Humanscale Freedom · oficina ergonómica
SIHOO Doro C300 · oficina de malla
SIHOO M57 · oficina de malla
FlexiSpot BS11 Pro · oficina ergonómica
Ergohuman Elite 2 · oficina de malla
Autonomous ErgoChair Pro · oficina ergonómica
Songmics OBG62B · gaming tipo racing
Newskill Kitsune · gaming tipo racing
`);
  const gameRows = `
Grand Theft Auto VI|Acción / mundo abierto|PC sin requisitos oficiales publicados|Gama alta actual, solo como margen orientativo; esperar ficha PC|PC y fecha sin confirmar oficialmente en esta ficha
Resident Evil Requiem|Survival horror|Consultar requisitos oficiales en Steam/editor|Gama media/alta según resolución; verificar benchmarks|Requisitos varían con parches y ajustes
Forza Horizon 6|Conducción / mundo abierto|Consultar requisitos oficiales|Gama media/alta orientativa|Verifica publicación y requisitos en la ficha de PC
Crimson Desert|Acción / mundo abierto|Consultar requisitos oficiales|Gama alta orientativa|Rendimiento depende de ajustes y parche
Call of Duty: Modern Warfare 4|Acción / FPS|No confirmar sin ficha oficial|No recomendar GPU hasta confirmar lanzamiento y requisitos|Título/fecha deben verificarse en fuente oficial
Control Resonant|Acción / aventura|Consultar requisitos oficiales de Remedy o Steam|Gama alta para RT; revisa pruebas independientes|Revisa la versión, los ajustes y los requisitos vigentes
Mortal Shell II|Soulslike|No confirmados aquí|Pendiente de requisitos oficiales|No basar compra en rumores
Assassin's Creed Black Flag Resynced|Acción / aventura|Verificar nombre y ficha oficial|Pendiente de requisitos oficiales|Confirmar ficha editorial antes de comprar
Nioh 3|Acción / soulslike|Consultar ficha oficial|Gama media/alta orientativa|Ajustes y soporte pueden cambiar
The Blood of Dawnwalker|RPG / acción|No confirmados aquí|Pendiente de requisitos oficiales|No prometer FPS
Pragmata|Acción / ciencia ficción|Consultar ficha oficial|Gama media/alta orientativa|Comprobar requisitos de la versión PC
Hytale|Aventura / sandbox|Consultar ficha oficial|Orientación pendiente de versión final|Requisitos pueden cambiar durante desarrollo
Cyberpunk 2077|RPG / mundo abierto|Ver requisitos oficiales de CD Projekt|RTX 5070 Ti o superior como orientación para RT pesado; revisar benchmarks|Path tracing exige escalado y GPU potente
Counter-Strike 2|FPS competitivo|Ver requisitos oficiales de Steam|GPU de entrada actual puede bastar; prioriza CPU/FPS y monitor|FPS dependen mucho de CPU, mapa y ajustes
VALORANT|FPS competitivo|Requisitos oficiales de Riot|GPU integrada moderna puede ser suficiente para empezar|Busca latencia y estabilidad, no solo calidad gráfica
Fortnite|Battle royale|Requisitos oficiales de Epic|Gama media para calidad alta; modos competitivos requieren ajustes|Nanite/Lumen cambian mucho la carga
Baldur's Gate 3|RPG|Requisitos oficiales de Larian/Steam|Gama media para 1440p según ajustes|Comprueba requisitos actualizados
Alan Wake 2|Survival horror|Requisitos oficiales de Remedy|Gama alta para RT; bajar RT reduce carga|Muy exigente con trazado de rayos
Indiana Jones and the Great Circle|Aventura|Requisitos oficiales de Bethesda|GPU compatible con trazado de rayos obligatorio; verificar lista oficial|Comprueba soporte de hardware mínimo
Doom: The Dark Ages|FPS|Requisitos oficiales de id/Bethesda|Gama media/alta según resolución|Verifica GPU mínima y VRAM en la ficha oficial
Monster Hunter Wilds|Acción / caza|Requisitos oficiales de Capcom|Gama media/alta; comprueba estado de optimización|Benchmarks y parches importan
Elden Ring|Acción / RPG|Requisitos oficiales de FromSoftware|Gama media actual para 1440p orientativa|Límite de FPS y mods alteran experiencia
Hogwarts Legacy|Acción / RPG|Requisitos oficiales de Warner Bros.|Gama media/alta con RT; VRAM importa|Carga de texturas y RT puede variar
The Witcher 3: Wild Hunt|RPG|Requisitos oficiales de CD Projekt|Gama media para raster; alta para RT|La versión next-gen es más exigente
Microsoft Flight Simulator 2024|Simulación|Requisitos oficiales de Microsoft|CPU, RAM y GPU importan; gama alta para 4K|Streaming y configuración afectan rendimiento
Starfield|RPG / ciencia ficción|Requisitos oficiales de Bethesda|Gama media/alta orientativa|Comprobar parches y benchmarks actuales
Black Myth: Wukong|Acción / aventura|Requisitos oficiales de Game Science|Gama alta para RT/4K|Escalado puede ser necesario
F1 25|Conducción / simulación|Consultar requisitos oficiales|Gama media/alta según RT y resolución|Comprueba soporte de RT
The Elder Scrolls IV: Oblivion Remastered|RPG|Consultar requisitos oficiales|Gama media/alta orientativa|Verifica requisitos tras actualizaciones
The Last of Us Part II Remastered|Aventura|Requisitos oficiales de PlayStation PC/Steam|Gama media/alta orientativa|Comprueba versión y actualización
`;
  const games = mk('games', gameRows, line => { const [name,genre,min,ideal,note] = line.split('|'); return {name,genre,min,ideal,note}; });
  return [...pcs, ...gpus, ...monitors, ...peripherals, ...chairs, ...games];
})();
if (typeof window !== 'undefined') window.CATALOG = CATALOG;
