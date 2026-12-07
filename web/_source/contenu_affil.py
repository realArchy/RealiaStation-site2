"""Contenu — page « Affiliations » (fiches matériel), quatre langues.

La page est écrite à la main (hors de la boucle du générateur) : ses textes vivent
donc ici en clés `aff.*`, et `generer.py` les verse dans `traductions.js` pour que
`i18n.js` puisse les appliquer aux éléments porteurs de `data-t`.

Règle : les noms de composants, les tensions, les fréquences et les prix ne se
traduisent pas. Seuls les rôles, les explications et les étiquettes changent.
"""

from contenu_1 import T

AFFIL = {
    # ---- en-tête de page ---------------------------------------------------
    "aff.badge": T("Fiches techniques", "Technical sheets", "Fichas técnicas", "技术清单"),
    "aff.h1a": T("Le matériel,", "The hardware,", "O material,", "硬件，"),
    "aff.h1b": T("fiche par fiche", "sheet by sheet", "ficha por ficha", "逐项列出"),
    "aff.lead": T(
        "Cette page existe pour une raison précise : si quelqu'un veut reproduire le montage, "
        "il ne doit pas avoir à deviner quoi acheter. Chaque composant a son rôle, ses "
        "caractéristiques utiles et — dès qu'ils sont disponibles — son lien et sa fiche technique.",
        "This page exists for one reason: if someone wants to reproduce the build, they should "
        "not have to guess what to buy. Each component has its role, its useful specifications "
        "and — as soon as they are available — its link and its technical sheet.",
        "Esta página existe por um motivo preciso: se alguém quer reproduzir a montagem, não deve "
        "ter de adivinhar o que comprar. Cada componente tem a sua função, as suas características "
        "úteis e — assim que estiverem disponíveis — o seu link e a sua ficha técnica.",
        "这一页只为一件事存在：如果有人想复制这套装配，不该靠猜来决定买什么。每个元件都有它的作用、"
        "有用的参数，以及——一经可用——它的链接和技术说明。"),

    # ---- transparence & mention légale ------------------------------------
    "aff.tp_t": T("Transparence sur les liens.", "Transparency about links.",
                  "Transparência sobre os links.", "关于链接的透明说明。"),
    "aff.tp_p": T(
        "Un seul programme d'affiliation est actif à ce jour : Amazon Partenaires, sous l'étiquette "
        "rexoia-21. Quand un lien porte cette étiquette, l'achat nous verse une commission — le prix "
        "payé ne change pas. Les autres enseignes restent des exemples en attente de contrat : aucun "
        "lien affilié n'y est actif, et aucun ne le sera sans mention explicite. Si un composant est "
        "remplacé par un meilleur, la fiche est mise à jour avec la raison — pas discrètement remplacée.",
        "Only one affiliate programme is active today: Amazon Associates, under the tag rexoia-21. "
        "When a link carries that tag, the purchase pays us a commission — the price you pay does "
        "not change. The other retailers remain examples awaiting a contract: no affiliate link is "
        "active there, and none will be without an explicit note. If a component is replaced by a "
        "better one, this sheet is updated with the reason — not quietly swapped.",
        "Só um programa de afiliação está ativo hoje: Amazon Associados, com a etiqueta rexoia-21. "
        "Quando um link leva essa etiqueta, a compra paga-nos uma comissão — o preço pago não muda. "
        "As outras lojas continuam exemplos à espera de contrato: nenhum link de afiliado está ativo "
        "ali, e nenhum estará sem indicação explícita. Se um componente for substituído por um "
        "melhor, a ficha é atualizada com o motivo — não trocada em silêncio.",
        "目前只有一个联盟项目在运作：亚马逊联盟，标签为 rexoia-21。带该标签的链接在成交后会给我们佣金，"
        "您支付的价格不变。其他商家仍是等待签约的示例：那里没有任何联盟链接在运作，未经明确标注也不会有。"
        "如果某个元件被更好的替换，这一页会写明原因——不会悄悄换掉。"),

    # ---- cartes de soutien -------------------------------------------------
    "aff.soutien_t": T("Soutenir sans rien acheter", "Support without buying anything",
                       "Apoiar sem comprar nada", "不买东西也能支持"),
    "aff.kofi_d": T("contribution libre, sans contrepartie", "free contribution, no reward",
                    "contribuição livre, sem contrapartida", "自由捐赠，无回报"),
    "aff.sponsors_d": T("don récurrent, sans frais de plateforme : 100 % reversé au projet",
                        "recurring donation, no platform fee: 100% goes to the project",
                        "doação recorrente, sem taxa de plataforma: 100% vai para o projeto",
                        "定期捐赠，无平台手续费：100% 用于项目"),
    "aff.oc_d": T("contributions régulières, dépenses publiées",
                  "regular contributions, published expenses",
                  "contribuições regulares, despesas publicadas",
                  "定期出资，账目公开"),

    # ---- sections ----------------------------------------------------------
    "aff.s1": T("01 — Acquisition biologique", "01 — Biological acquisition",
                "01 — Aquisição biológica", "01 — 生物信号采集"),
    "aff.s1_t": T("Lire le signal", "Read the signal", "Ler o sinal", "读取信号"),
    "aff.s2": T("02 — Stimulation", "02 — Stimulation", "02 — Estimulação", "02 — 刺激"),
    "aff.s2_t": T("Rendre l'assistance active", "Make the assistance active",
                  "Tornar a assistência ativa", "让辅助成为主动"),
    "aff.s3": T("03 — Surveillance", "03 — Monitoring", "03 — Supervisão", "03 — 监测"),
    "aff.s3_t": T("Les capteurs qui arrêtent la machine", "The sensors that stop the machine",
                  "Os sensores que param a máquina", "能让机器停下的传感器"),
    "aff.s4": T("04 — Poste nomade", "04 — Field workstation", "04 — Posto nómada", "04 — 移动工作站"),
    "aff.s4_t": T("Travailler là où le terrain est", "Work where the field is",
                  "Trabalhar onde está o terreno", "在实地工作"),

    # ---- étiquettes communes des fiches ------------------------------------
    "aff.role": T("Rôle", "Role", "Função", "作用"),
    "aff.points": T("Points clés", "Key points", "Pontos-chave", "要点"),
    "aff.voir": T("Voir en boutique", "See in the shop", "Ver na loja", "在商店查看"),
    "aff.fiche": T("Fiche technique", "Technical sheet", "Ficha técnica", "技术说明"),
    "aff.chiffrer": T("à chiffrer", "to be costed", "a orçar", "待定价"),

    # ---- fiche 1 · OpenBCI Cyton ------------------------------------------
    "aff.f1_l3": T("Pourquoi elle", "Why this one", "Por que esta", "为何选它"),
    "aff.f1_d1": T("Acquisition 8 canaux, référence du projet pour l'EEG et l'EMG de recherche.",
                   "8-channel acquisition, the project's reference for research EEG and EMG.",
                   "Aquisição de 8 canais, referência do projeto para EEG e EMG de pesquisa.",
                   "八通道采集，是项目在科研级 EEG 与 EMG 上的基准。"),
    "aff.f1_d2": T("8 canaux (16 avec Daisy), 250 Hz à 16 kHz, SDK Python, communauté documentée.",
                   "8 channels (16 with Daisy), 250 Hz to 16 kHz, Python SDK, documented community.",
                   "8 canais (16 com Daisy), 250 Hz a 16 kHz, SDK Python, comunidade documentada.",
                   "8 通道（加 Daisy 为 16），250 Hz 至 16 kHz，Python SDK，社区文档齐全。"),
    "aff.f1_d3": T("Signaux comparables à la littérature : sans ça, un résultat n'est pas discutable.",
                   "Signals comparable to the literature: without that, a result cannot be discussed.",
                   "Sinais comparáveis à literatura: sem isso, um resultado não é discutível.",
                   "信号可与文献对比：没有这一点，结果无从讨论。"),

    # ---- fiche 2 · MyoWare 2.0 --------------------------------------------
    "aff.f2_l3": T("Limite assumée", "Accepted limit", "Limite assumida", "已知局限"),
    "aff.f2_d1": T("Capteur EMG prêt à l'emploi, pour tester en déplacement sans risquer la carte de labo.",
                   "Ready-to-use EMG sensor, to test on the move without risking the lab board.",
                   "Sensor EMG pronto a usar, para testar em movimento sem arriscar a placa de laboratório.",
                   "即用型肌电传感器，可在移动中测试，不必冒险动用实验室板卡。"),
    "aff.f2_d2": T("Sortie analogique et enveloppe, alimentation 3,3–5 V, électrodes jetables.",
                   "Analogue and envelope output, 3.3–5 V supply, disposable electrodes.",
                   "Saída analógica e envelope, alimentação 3,3–5 V, elétrodos descartáveis.",
                   "模拟输出与包络输出，供电 3.3–5 V，一次性电极。"),
    "aff.f2_d3": T("Bruit plus élevé que l'ADS1299 : c'est un capteur de terrain, pas de mesure fine.",
                   "Noisier than the ADS1299: it is a field sensor, not a fine measurement tool.",
                   "Mais ruidoso que o ADS1299: é um sensor de campo, não de medida fina.",
                   "噪声高于 ADS1299：它是现场传感器，不是精密测量工具。"),

    # ---- fiche 3 · ADS1299 ------------------------------------------------
    "aff.f3_l3": T("À prévoir", "To plan for", "A prever", "需要预留"),
    "aff.f3_d1": T("Étage d'entrée du banc : 8 canaux, faible bruit, gain programmable.",
                   "Front end of the bench: 8 channels, low noise, programmable gain.",
                   "Estágio de entrada do banco: 8 canais, baixo ruído, ganho programável.",
                   "台架的输入级：8 通道、低噪声、可编程增益。"),
    "aff.f3_d2": T("24 bits, bruit de référence ~1 µV, interface SPI, alimentation isolée obligatoire.",
                   "24 bits, ~1 µV reference noise, SPI interface, isolated supply required.",
                   "24 bits, ruído de referência ~1 µV, interface SPI, alimentação isolada obrigatória.",
                   "24 位，基准噪声约 1 µV，SPI 接口，必须使用隔离电源。"),
    "aff.f3_d3": T("Carte porteuse et isolation à concevoir : ce n'est pas un module plug-and-play.",
                   "Carrier board and isolation to design: this is not a plug-and-play module.",
                   "Placa porta e isolamento a projetar: não é um módulo plug-and-play.",
                   "需自行设计载板与隔离：它不是即插即用的模块。"),

    # ---- fiche 4 · module FES ---------------------------------------------
    "aff.f4_l3": T("État", "Status", "Estado", "状态"),
    "aff.f4_d1": T("Stimulation électrique fonctionnelle : contracter un muscle au bon moment.",
                   "Functional electrical stimulation: contract a muscle at the right moment.",
                   "Estimulação elétrica funcional: contrair um músculo no momento certo.",
                   "功能性电刺激：在恰当的时机让肌肉收缩。"),
    "aff.f4_d2": T("Isolation galvanique, limitation de courant matérielle, sortie d'horloge pour le blanking.",
                   "Galvanic isolation, hardware current limiting, clock output for blanking.",
                   "Isolamento galvânico, limitação de corrente por hardware, saída de relógio para o blanking.",
                   "电气隔离、硬件限流、用于 blanking 的时钟输出。"),
    "aff.f4_d3": T("Aucun module retenu. C'est une décision de sécurité, pas un choix de confort.",
                   "No module selected. This is a safety decision, not a matter of convenience.",
                   "Nenhum módulo escolhido. É uma decisão de segurança, não de conforto.",
                   "尚未选定任何模块。这是安全决定，不是图省事。"),

    # ---- fiche 5 · BNO085 -------------------------------------------------
    "aff.f5_l3": T("Position", "Position", "Posição", "安装位置"),
    "aff.f5_d1": T("Orientation du thorax et du bassin : inclinaison, détection de chute.",
                   "Thorax and pelvis orientation: tilt, fall detection.",
                   "Orientação do tórax e da bacia: inclinação, deteção de queda.",
                   "胸部与骨盆姿态：倾角与跌倒检测。"),
    "aff.f5_d2": T("Fusion embarquée (quaternion), 100 Hz, I²C/UART, sortie stable sans filtre maison.",
                   "On-board fusion (quaternion), 100 Hz, I²C/UART, stable output without a home-made filter.",
                   "Fusão embarcada (quaternião), 100 Hz, I²C/UART, saída estável sem filtro caseiro.",
                   "板载融合（四元数），100 Hz，I²C/UART，无需自写滤波即可稳定输出。"),
    "aff.f5_d3": T("Un sur le thorax (T4), un sur le sacrum.",
                   "One on the thorax (T4), one on the sacrum.",
                   "Um no tórax (T4), um no sacro.",
                   "一个在胸部（T4），一个在骶骨。"),

    # ---- fiche 6 · LD19 ---------------------------------------------------
    "aff.f6_l3": T("Limite", "Limit", "Limite", "局限"),
    "aff.f6_d1": T("Distance au sol et obstacle sur la trajectoire — le seuil de sécurité le plus simple à comprendre.",
                   "Ground distance and obstacles on the path — the easiest safety threshold to understand.",
                   "Distância ao solo e obstáculo na trajetória — o limiar de segurança mais simples de entender.",
                   "与地面的距离和路径上的障碍——最容易理解的安全阈值。"),
    "aff.f6_d2": T("360°, 0,02–12 m, 10 Hz, UART, monté à 200 mm du sol.",
                   "360°, 0.02–12 m, 10 Hz, UART, mounted 200 mm above the ground.",
                   "360°, 0,02–12 m, 10 Hz, UART, montado a 200 mm do solo.",
                   "360°，0.02–12 m，10 Hz，UART，离地 200 mm 安装。"),
    "aff.f6_d3": T("Aveugle sur les surfaces très absorbantes ou sous forte lumière directe.",
                   "Blind to highly absorbent surfaces or strong direct light.",
                   "Cego em superfícies muito absorventes ou sob luz direta forte.",
                   "面对强吸收表面或强烈直射光时会失效。"),

    # ---- fiche 7 · RD-03D -------------------------------------------------
    "aff.f7_l3": T("Complément", "Complement", "Complemento", "互补"),
    "aff.f7_d1": T("Présence et vitesse radiale : détecter qu'il n'y a plus personne devant le portique.",
                   "Presence and radial speed: detect that nobody is in front of the frame any more.",
                   "Presença e velocidade radial: detetar que já não há ninguém à frente do pórtico.",
                   "存在与径向速度：判断门架前是否已经没人。"),
    "aff.f7_d2": T("Insensible à la lumière et aux vêtements, portée de quelques mètres, sortie UART.",
                   "Unaffected by light and clothing, range of a few metres, UART output.",
                   "Insensível à luz e à roupa, alcance de alguns metros, saída UART.",
                   "不受光线与衣物影响，作用距离数米，UART 输出。"),
    "aff.f7_d3": T("Ne remplace pas le LiDAR : l'un voit le sol, l'autre voit la personne.",
                   "It does not replace the LiDAR: one sees the ground, the other sees the person.",
                   "Não substitui o LiDAR: um vê o solo, o outro vê a pessoa.",
                   "它不替代 LiDAR：一个看地面，一个看人。"),

    # ---- fiche 8 · dock Thunderbolt ---------------------------------------
    "aff.f8_l3": T("Pourquoi", "Why", "Porquê", "为何"),
    "aff.f8_d1": T("Transformer un portable en poste à trois écrans, avec alimentation et Ethernet.",
                   "Turn a laptop into a three-screen workstation, with power and Ethernet.",
                   "Transformar um portátil num posto de três ecrãs, com alimentação e Ethernet.",
                   "把笔记本变成三屏工作站，带供电与有线网络。"),
    "aff.f8_d2": T("TB3/TB4, 2 sorties vidéo minimum, alimentation ≥ 85 W, Ethernet.",
                   "TB3/TB4, at least 2 video outputs, power ≥ 85 W, Ethernet.",
                   "TB3/TB4, no mínimo 2 saídas de vídeo, alimentação ≥ 85 W, Ethernet.",
                   "TB3/TB4，至少 2 路视频输出，供电 ≥ 85 W，以太网。"),
    "aff.f8_d3": T("La condition du travail de terrain : mêmes écrans, mêmes réflexes, n'importe où.",
                   "The condition for field work: same screens, same reflexes, anywhere.",
                   "A condição do trabalho de campo: os mesmos ecrãs, os mesmos reflexos, em qualquer lugar.",
                   "实地工作的前提：同样的屏幕、同样的手感，在任何地方。"),

    # ---- fiche 9 · écrans portables ---------------------------------------
    "aff.f9_l3": T("Arbitrage", "Trade-off", "Arbitragem", "取舍"),
    "aff.f9_d1": T("Compléter l'écran du portable : code, courbes et documentation en même temps.",
                   "Extend the laptop screen: code, plots and documentation at the same time.",
                   "Completar o ecrã do portátil: código, gráficos e documentação ao mesmo tempo.",
                   "扩展笔记本屏幕：同时看代码、曲线和文档。"),
    "aff.f9_d2": T("15,6\", alimentation USB-C, moins de 800 g, étui rigide.",
                   "15.6\", USB-C power, under 800 g, rigid case.",
                   "15,6\", alimentação USB-C, menos de 800 g, capa rígida.",
                   "15.6 英寸，USB-C 供电，不足 800 g，硬壳保护套。"),
    "aff.f9_d3": T("Deux petits écrans valent mieux qu'un grand quand il faut tout porter à une main.",
                   "Two small screens beat one large one when everything must be carried one-handed.",
                   "Dois ecrãs pequenos valem mais do que um grande quando é preciso levar tudo com uma mão.",
                   "要单手搬运全部设备时，两块小屏胜过一块大屏。"),

    # ---- bas de page -------------------------------------------------------
    "aff.ou_t": T("Où en sont les fiches", "Where the sheets stand", "Onde estão as fichas", "说明进度"),
    "aff.ou_p": T(
        "Les liens produits passent par la boutique ; les fiches techniques détaillées sont en cours "
        "de rédaction. Cette page existe pour recueillir des retours d'usage : dites-nous ce qui "
        "manque, ce qui est clair et ce qui ne l'est pas.",
        "Product links go through the shop; the detailed technical sheets are being written. This "
        "page exists to collect field feedback: tell us what is missing, what is clear and what is not.",
        "Os links de produtos passam pela loja; as fichas técnicas detalhadas estão a ser escritas. "
        "Esta página existe para recolher retornos de uso: diga-nos o que falta, o que está claro e o "
        "que não está.",
        "产品链接经商店跳转；详细的技术说明正在撰写。这一页用来收集使用反馈：请告诉我们缺什么、"
        "哪里清楚、哪里不清楚。"),
    "aff.cta_boutique": T("Aller à la boutique", "Go to the shop", "Ir à loja", "前往商店"),
    "aff.cta_soutenir": T("Soutenir le projet", "Support the project", "Apoiar o projeto", "支持该项目"),
}
