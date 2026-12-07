"""Contenu du site R'ExoIA — source unique, quatre langues.

Chaque chaîne est écrite quatre fois : français (langue de travail), anglais,
portugais brésilien et chinois simplifié. Le générateur produit le HTML français
avec les clés `data-t`, puis `i18n.js` avec les trois autres langues.

Règle tenue partout : pas de traduction automatique déguisée. Les textes longs
(le récit de l'Architecte) sont intégraux en français — c'est le texte de
l'auteur — et fidèlement condensés dans les trois autres langues.
"""


def T(fr, en, pt, zh):
    return {"fr": fr, "en": en, "pt": pt, "zh": zh}


# ---------------------------------------------------------------------------
# Navigation et éléments communs
# ---------------------------------------------------------------------------
NAV = {
    "nav.accueil":  T("Accueil", "Home", "Início", "首页"),
    "nav.virtuel":  T("Labo virtuel", "Virtual Lab", "Laboratório virtual", "虚拟实验室"),
    "nav.neuroexo": T("R'ExoIA", "R'ExoIA", "R'ExoIA", "R'ExoIA"),
    "nav.devkit":   T("RealiaDevKit", "RealiaDevKit", "RealiaDevKit", "RealiaDevKit"),
    "nav.realia":   T("RealiaStation", "RealiaStation", "RealiaStation", "RealiaStation"),
    "nav.luna":     T("LunaGalaxie", "LunaGalaxie", "LunaGalaxie", "LunaGalaxie"),
    "nav.app":      T("R'Station", "R'Station", "R'Station", "R'Station"),
    "nav.social":   T("Projet social", "Social project", "Projeto social", "社会项目"),
    "nav.blueprint": T("Plans & Architecture", "Plans & Architecture", "Planos e arquitetura", "蓝图与架构"),
    "nav.archi":    T("L'Architecte", "The Architect", "O Arquiteto", "建筑师"),
    "nav.avancement": T("Avancement", "Progress", "Andamento", "进展"),
    "nav.cabinet":  T("Cabinet & Services", "Cabinet & Services", "Gabinete & Serviços", "工作室与服务"),
    "nav.wishlist": T("Mon équipement", "My gear", "Meu equipamento", "我的装备"),
    "nav.reexp":     T("Réexpédition DOM-TOM", "Overseas forwarding", "Reexpedição ultramar", "海外属地转运"),
    "nav.boutique": T("Boutique du Collectif", "Collective shop", "Loja do Coletivo", "集体商店"),

    "menu.ouvrir":  T("Ouvrir le menu", "Open menu", "Abrir o menu", "打开菜单"),
    "menu.fermer":  T("Fermer le menu", "Close menu", "Fechar o menu", "关闭菜单"),
    "menu.eco":     T("L'écosystème R'ExoIA", "The R'ExoIA ecosystem", "O ecossistema R'ExoIA", "R'ExoIA 生态"),
    "menu.univers": T("L'univers & l'impact", "The universe & impact", "O universo e o impacto", "世界与影响"),
    "menu.langue":  T("Langue", "Language", "Idioma", "语言"),
    "commun.par": T("par", "by", "por", "由"),
    "commun.defiler": T("Défiler", "Scroll", "Rolar", "向下滚动"),
    "menu.services": T("Services & boutique", "Services & shop", "Serviços e loja", "服务与商店"),
    "menu.reexp":   T("Réexpédition DOM-TOM", "Overseas forwarding", "Reexpedição ultramarina", "海外属地转运"),
    "index.etape_cta": T("Explorer cette étape", "Explore this step", "Explorar esta etapa", "探索这一步"),
    "index.fin_lead": T(
        "Ko-fi est ouvert : vous pouvez soutenir R'ExoIA dès maintenant. "
        "Notre collectif Open Collective est ouvert aussi, pour les contributions régulières et les dépenses publiées.",
        "Ko-fi is open: you can support R'ExoIA right now. "
        "Our Open Collective is open too, for recurring contributions and published expenses.",
        "O Ko-fi está aberto: pode apoiar o R'ExoIA desde já. "
        "O nosso coletivo Open Collective também está aberto, para contribuições regulares e despesas publicadas.",
        "Ko-fi 已开放：您现在就可以支持 R'ExoIA。"
        "我们的 Open Collective 也已开放，适合定期捐助，账目公开。"),
    
    "index.fin_cta": T("Soutenir sur Ko-fi", "Support on Ko-fi", "Apoiar no Ko-fi", "在 Ko-fi 上支持"),
    
    "index.fin_liste": T("Voir ce qu'il reste à financer", "See what is still to fund", "Ver o que falta financiar", "查看尚缺的资金"),
    
    "commun.soutenir": T("Soutenir", "Support", "Apoiar", "支持"),
    "commun.reperes":  T("Repères", "Markers", "Marcadores", "要点"),
    "commun.retour":   T("← Accueil", "← Home", "← Início", "← 首页"),
    "commun.suivant":  T("Tiroir suivant", "Next drawer", "Próxima gaveta", "下一个抽屉"),
    "commun.dernier":  T("Dernier tiroir", "Last drawer", "Última gaveta", "最后一个抽屉"),
    "commun.nonmed":   T("projet libre · prototype de recherche, non dispositif médical",
                         "open-source project · research prototype, not a medical device",
                         "projeto aberto · protótipo de pesquisa, não é dispositivo médico",
                         "开源项目 · 研究原型，非医疗器械"),
    "commun.pied_liens": T("Équipements", "Equipment", "Equipamentos", "设备"),
    "commun.bientot":  T("Bientôt", "Coming soon", "Em breve", "即将推出"),

    "audio.titre":     T("Luna · bande-son", "Luna · soundtrack", "Luna · trilha sonora", "Luna · 原声"),
    "audio.jouer":     T("Écouter Luna", "Play Luna", "Ouvir Luna", "播放 Luna"),
    "audio.pause":     T("Mettre en pause", "Pause", "Pausar", "暂停"),
}

# ---------------------------------------------------------------------------
# 1. Accueil
# ---------------------------------------------------------------------------
ACCUEIL = {
    "index.slogan1": T("On capte, on stimule, on simule.",
                 "We sense, we stimulate, we simulate.",
                 "Captamos, estimulamos, simulamos.",
                 "我们采集，我们刺激，我们仿真。"),
    "index.slogan2": T("Le chemin est là, c'est le parcourir qui va l'élargir.",
                 "The path is there; walking it is what will widen it.",
                 "O caminho está lá; é percorrê-lo que vai alargá-lo.",
                 "路就在那里，走上去，它才会变宽。"),
    "index.badge": T("🚧 EN CHANTIER — WEBSITE ÉVOLUTIF",
                     "🚧 WORK IN PROGRESS — EVOLVING WEBSITE",
                     "🚧 EM OBRAS — SITE EM EVOLUÇÃO",
                     "🚧 建设中 — 第一阶段 Beta 发布"),
    "index.bienvenue": T("Bienvenue dans l'aventure !",
                         "Welcome to the adventure!",
                         "Bem-vindo à aventura!",
                         "欢迎来到这场冒险！"),
    "index.ligne_1": T("Un exosquelette", "An exoskeleton", "Um exoesqueleto", "外骨骼"),
    
    "index.ligne_2": T("pour remarcher", "to walk again", "para voltar a andar", "重新行走"),
    
    "index.ligne_3": T("", "", "", ""),
    
    "index.titre_1": T("De l'étincelle à l'impulsion",
                       "From the spark to the impulse",
                       "Da faísca ao impulso",
                       "从火花到冲动"),
    "index.titre_2": T("De l'étincelle à l'impulsion — recherche ouverte, Macaíba, Brésil",
                         "From the spark to the impulse — open research, Macaíba, Brazil",
                         "Da faísca ao impulso — pesquisa aberta, Macaíba, Brasil",
                         "从火花到冲动——开放研究，巴西 Macaíba"),
    
    "index.quoi": T("Exosquelette de rééducation pour une lésion médullaire C6-C7 incomplète.",
                    "A rehabilitation exoskeleton for an incomplete C6-C7 spinal cord injury.",
                    "Exoesqueleto de reabilitação para uma lesão medular C6-C7 incompleta.",
                    "面向 C6-C7 不完全性脊髓损伤的康复外骨骼。"),
    "index.quoi_etat": T("Prototype en construction, entre la France et le Brésil.",
                         "A prototype under construction, between France and Brazil.",
                         "Um protótipo em construção, entre a França e o Brasil.",
                         "正在建造中的原型，横跨法国与巴西。"),
    "index.cta_avancement": T("Voir l'avancement", "See the progress",
                              "Ver o andamento", "查看进展"),
    "index.cta_music": T("Play music", "Play music", "Play music", "Play music"),
    "index.banniere": T("De l'étincelle à l'impulsion, un exosquelette pour l'avenir",
                        "From the spark to the impulse, an exoskeleton for the future",
                        "Da faísca ao impulso, um exoesqueleto para o futuro",
                        "从火花到冲动，一台面向未来的外骨骼"),
    "index.sous": T("Neuro-robotique libre, IA agentique et solidarité internationale. Un prototype de recherche, publié au fur et à mesure.",
                    "Open-source neuro-robotics, agentic AI and international solidarity. A research prototype, published as it goes.",
                    "Neuro-robótica aberta, IA agêntica e solidariedade internacional. Um protótipo de pesquisa, publicado à medida que avança.",
                    "开源神经机器人、智能体人工智能与国际团结。一个逐步公开的研究原型。"),
    "index.cta1": T("Activer l'expérience & écouter Luna",
                    "Start the experience & listen to Luna",
                    "Ativar a experiência e ouvir Luna",
                    "开启体验并聆听 Luna"),
    "index.cta2": T("Lire le manifeste", "Read the manifesto", "Ler o manifesto", "阅读宣言"),

    "index.titre": T("Le carnet de bord, ouvert", "The logbook, open", "O caderno de bordo, aberto", "公开的研发日志"),
    
    "index.lead": T("R'ExoIA est une recherche ouverte : un exosquelette de rééducation piloté par les signaux du corps. On publie les plans, les mesures et les échecs — pour que d'autres puissent refaire le chemin.",
                      "R'ExoIA is open research: a rehabilitation exoskeleton driven by the body's own signals. We publish the plans, the measurements and the failures — so others can walk the same road.",
                      "R'ExoIA é uma pesquisa aberta: um exoesqueleto de reabilitação pilotado pelos sinais do corpo. Publicamos os planos, as medições e os fracassos — para que outros possam refazer o caminho.",
                      "R'ExoIA 是一项开放研究：由身体自身信号驱动的康复外骨骼。我们公开图纸、测量与失败——让其他人能重走这条路。"),
    
    "index.reboot_titre": T("2006 — le nouveau départ", "2006 — a new start",
                            "2006 — o recomeço", "2006 — 重新出发"),
    "index.reboot_txt": T("Un accident. Une vie s'arrête, une autre commence. Huit ans plus tard, une image vue à la télévision lui donnera sa direction.",
                          "An accident. One life stops, another begins. Eight years later, an image seen on television will give it a direction.",
                          "Um acidente. Uma vida termina, outra começa. Oito anos depois, uma imagem vista na televisão vai dar-lhe uma direção.",
                          "一场事故。一种生活结束，另一种开始。八年后，电视上的一个画面为它指明了方向。"),
    "index.histoire_titre": T("Le déclic : 12 juin 2014", "The trigger: 12 June 2014", "O estalo: 12 de junho de 2014", "那一刻：2014 年 6 月 12 日"),
    "index.histoire_1": T("Coupe du monde, São Paulo. Un patient paraplégique se lève de son fauteuil et donne le coup d'envoi, porté par l'exosquelette du Dr Miguel Nicolelis. Des millions de personnes voient la scène ; une seule décide que ce sera sa vie.",
                         "World Cup, São Paulo. A paraplegic patient rises from his wheelchair and kicks off the tournament, supported by Dr Miguel Nicolelis's exoskeleton. Millions see it; one person decides this will be his life.",
                         "Copa do mundo, São Paulo. Um paciente paraplégico se levanta da cadeira e dá o pontapé inicial, sustentado pelo exoesqueleto do Dr. Miguel Nicolelis. Milhões veem a cena; uma pessoa decide que será a sua vida.",
                         "世界杯，圣保罗。一位截瘫患者从轮椅上站起，在 Miguel Nicolelis 博士的外骨骼支撑下开球。数百万人看到了这一幕；其中一个人决定，这就是他的一生。"),
    "index.histoire_2": T("L'idée mûrit pendant des années, sans laboratoire ni budget — juste une conviction et un carnet. Puis l'IA arrive, la machine de calcul se monte, et l'acte 3 rejoint la phase 1 : un banc d'essai mesurable, ouvert, publié.",
                         "The idea matures for years, with no lab and no budget — just a conviction and a notebook. Then AI arrives, the compute machine gets built, and act 3 joins phase 1: a measurable, open, published test bench.",
                         "A ideia amadurece por anos, sem laboratório nem orçamento — só uma convicção e um caderno. Depois chega a IA, a máquina de cálculo é montada, e o ato 3 junta-se à fase 1: uma bancada de testes mensurável, aberta, publicada.",
                         "这个想法酝酿多年，没有实验室，也没有预算——只有一份信念和一本笔记。然后人工智能到来，计算主机搭起，第一阶段成为可能：一个可测量、开放、公开的试验台。"),

    "index.orient_titre": T("Le chemin, étape par étape", "The path, step by step", "O caminho, passo a passo", "这条路，一步一步"),
    "index.orient_lead": T("Chaque tiroir du site correspond à une étape du projet. Tu peux les lire dans l'ordre, ou sauter à celle qui t'intéresse.",
                           "Each drawer of the site is a step of the project. Read them in order, or jump to the one you care about.",
                           "Cada gaveta do site é uma etapa do projeto. Leia em ordem, ou vá direto à que interessa.",
                           "网站的每个抽屉都是项目的一个阶段。你可以按顺序读，也可以直接跳到感兴趣的那一个。"),
}

# Cartes d'orientation : clé de page → (titre, description)
ORIENT = [
    ("virtuel.html", "virtuel.carte", T("Labo virtuel", "Virtual Lab", "Laboratório virtual", "虚拟实验室"),
     T("Le corps avant le métal : simuler pour ne pas usiner à l'aveugle.", "Body before metal: simulate instead of machining blind.", "O corpo antes do metal: simular em vez de usinar às cegas.", "先有身体，后有金属：先仿真，而不是盲目加工。")),
    ("rexoia.html", "neuroexo.carte", T("Harnais R'ExoIA", "R'ExoIA harness", "Arnês R'ExoIA", "R'ExoIA 束具"),
     T("La boucle dure : sEMG, FES et sécurité sous 20 ms.", "The hard loop: sEMG, FES and safety under 20 ms.", "O laço duro: sEMG, FES e segurança abaixo de 20 ms.", "硬实时回路：20 毫秒内的 sEMG、FES 与安全。")),
    ("devkit.html", "devkit.carte", T("Harnais RealiaDevKit", "RealiaDevKit harness", "Arnês RealiaDevKit", "RealiaDevKit 背具"),
     T("L'usine logicielle qui construit tout le reste.", "The software factory that builds everything else.", "A fábrica de software que constrói todo o resto.", "构建其他一切的软件工厂。")),
    ("realiastation.html", "realia.carte", T("RealiaStation", "RealiaStation", "RealiaStation", "RealiaStation"),
     T("Le cabinet d'étude où se pilotent les sous-agents.", "The study where sub-agents are orchestrated.", "O gabinete onde os subagentes são orquestrados.", "指挥子智能体的工作室。")),
    ("lunagalaxie.html", "luna.carte", T("LunaGalaxie", "LunaGalaxie", "LunaGalaxie", "LunaGalaxie"),
     T("La voix du projet, à bord du GhostSheller.", "The voice of the project, aboard the GhostSheller.", "A voz do projeto, a bordo do GhostSheller.", "项目的声音，乘坐 GhostSheller。")),
    ("meta-projet-social.html", "social.carte", T("Projet social — l'Îlot Intégré", "Social project — the Integrated Isle", "Projeto social — a Ilha Integrada", "社会项目——综合之岛"),
     T("Le modèle d'ONG réplicable, première pierre à Madagascar.", "The replicable NGO model, first stone in Madagascar.", "O modelo de ONG replicável, primeira pedra em Madagascar.", "可复制的非政府组织模式，第一站在马达加斯加。")),
    ("architecte.html", "archi.carte", T("L'Architecte", "The Architect", "O Arquiteto", "建筑师"),
     T("Une renaissance, une cause, une mission.", "A rebirth, a cause, a mission.", "Um renascimento, uma causa, uma missão.", "一次重生，一项事业，一个使命。")),
    ("setup-wishlist.html", "wish.carte", T("Liste matériel", "Hardware list", "Lista de material", "设备心愿单"),
     T("Financer un composant précis, pas un pot commun.", "Fund one precise component, not a pool.", "Financiar um componente exato, não um bolo.", "资助一个具体的部件，而不是一笔糊涂账。")),
    ("boutique.html", "boutique.carte", T("Boutique du Collectif", "Collective shop", "Loja do Coletivo", "集体商店"),
     T("Acheter comme d'habitude, financer le projet sans surcoût.", "Shop as usual, fund the project at no extra cost.", "Comprar como sempre, financiar o projeto sem custo extra.", "照常购物，零额外成本地资助项目。")),
    
]

# ---------------------------------------------------------------------------
# Accueil — bloc « Quoi / Pour qui / Pourquoi » et les trois actes (3 décemb.)
# ---------------------------------------------------------------------------
ACCUEIL.update({
    "index.quoi_t": T("Ce que c'est, à qui ça parle, pourquoi tout tient ensemble",
                      "What this is, who it is for, and why it all holds together",
                      "O que é, a quem se dirige e por que tudo se liga",
                      "这是什么、写给谁、为何彼此相连"),
    "index.quoi_1_l": T("Ce qu'est ce site", "What this site is", "O que é este site", "这个网站是什么"),
    "index.quoi_1_p": T(
        "Le carnet de bord ouvert d'un prototype d'exosquelette de rééducation piloté par IA — capteurs musculaires (sEMG) et électrostimulation (FES) sous 20 ms. Le développement se fait sur le terrain : trois mois à Macaíba, au Brésil, à dix minutes de l'Institut du Dr Miguel Nicolelis.",
        "The open logbook of an AI-piloted rehabilitation exoskeleton prototype — muscle sensors (sEMG) and electrical stimulation (FES) under 20 ms. The work happens in the field: three months in Macaíba, Brazil, ten minutes from Dr Miguel Nicolelis's institute.",
        "O caderno de bordo aberto de um protótipo de exosqueleto de reabilitação pilotado por IA — sensores musculares (sEMG) e eletroestimulação (FES) em menos de 20 ms. O desenvolvimento é feito em campo: três meses em Macaíba, no Brasil, a dez minutos do Instituto do Dr. Miguel Nicolelis.",
        "一个由 AI 驱动的康复外骨骼原型机的公开研发日志——肌电传感器（sEMG）与电刺激（FES），响应低于 20 毫秒。开发在实地进行：在巴西 Macaíba 驻留三个月，距 Miguel Nicolelis 博士研究所十分钟。"),
    
    "index.quoi_2_l": T("À qui il s'adresse", "Who it is for", "A quem se dirige", "写给谁"),
    "index.quoi_2_p": T(
        "Aux chercheurs et ingénieurs qui veulent tester et contribuer aux plans ouverts ; aux personnes touchées par une lésion médullaire ; à tous ceux qui veulent soutenir une technologie accessible.",
        "Researchers and engineers who want to test and contribute to the open plans; people affected by a spinal cord injury; everyone who wants to support accessible technology.",
        "A investigadores e engenheiros que queiram testar e contribuir para os planos abertos; às pessoas afetadas por lesão medular; a todos os que queiram apoiar tecnologia acessível.",
        "面向希望测试并参与开放图纸的研究者与工程师；面向脊髓损伤者；面向所有愿意支持可负担技术的人。"),
    "index.quoi_3_l": T("Pourquoi tout est lié", "Why it all connects", "Por que tudo está ligado", "为何彼此相连"),
    "index.quoi_3_p": T(
        "Le lien avec la Guyane n'est pas celui d'un élève : ma mère y était enseignante spécialisée. C'est elle qui m'a transmis une culture de l'autonomie pragmatique — faire par soi-même, avec ce qu'il y a, là où il n'y a rien.",
        "The link with French Guiana is not that of a pupil: my mother was a special-education teacher there. She is the one who passed on a culture of pragmatic autonomy — doing it yourself, with what you have, where there is nothing.",
        "O vínculo com a Guiana não é o de um aluno: minha mãe era professora de educação especial lá. Foi ela que me transmitiu uma cultura de autonomia pragmática — fazer por si mesmo, com o que existe, onde não há nada.",
        "我与圭亚那的联系并非来自学生身份：我的母亲在那里是特殊教育教师。正是她传给我一种务实的自主文化——靠自己、用手边的东西，在什么都没有的地方做出来。"),
    
    "index.quoi_lien": T("Lire le parcours complet", "Read the full story", "Ler o percurso completo", "阅读完整历程"),
    "index.acte1_t": T("Acte I — L'Architecte & la cause", "Act I — The Architect & the cause",
                       "Ato I — O Arquiteto e a causa", "第一幕——建筑师与初心"),
    "index.acte1_s": T("Le pourquoi", "The why", "O porquê", "为什么"),
    "index.acte1_l": T("« Tout part d'un vécu : reconquérir l'autonomie chez soi et la rendre réplicable là où il n'y a rien. »",
                       "« Everything starts from lived experience: regaining autonomy at home, and making it replicable where there is nothing. »",
                       "« Tudo parte de uma vivência: reconquistar a autonomia em casa e torná-la replicável onde não há nada. »",
                       "「一切都源于亲身经历：在家中重获自主，并让它在什么都没有的地方也能复制。」"),
    "index.acte2_t": T("Acte II — Le corps & l'exosquelette", "Act II — The body & the exoskeleton",
                       "Ato II — O corpo e o exosqueleto", "第二幕——身体与外骨骼"),
    "index.acte2_s": T("La machine", "The machine", "A máquina", "机器"),
    "index.acte2_l": T("« Pour tenir cette promesse sans usiner à l'aveugle, nous simulons le corps avant de construire le harnais ouvert. »",
                       "« To keep that promise without machining blind, we simulate the body before building the open harness. »",
                       "« Para cumprir essa promessa sem fabricar às cegas, simulamos o corpo antes de construir o arnês aberto. »",
                       "「为了不在盲目中加工，我们先模拟身体，再构建开放的束具。」"),
    "index.acte3_t": T("Acte III — L'atelier IA & la voix", "Act III — The AI workshop & the voice",
                       "Ato III — A oficina de IA e a voz", "第三幕——AI 工坊与声音"),
    "index.acte3_s": T("Le moteur", "The engine", "O motor", "引擎"),
    "index.acte3_l": T("« Sans gros laboratoire, c'est notre usine d'assistants IA souverains qui conçoit, vérifie et raconte chaque avancée. »",
                       "« With no big lab, it is our sovereign AI assistant factory that designs, checks and tells every step. »",
                       "« Sem grande laboratório, é a nossa fábrica de assistentes de IA soberanos que concebe, verifica e conta cada avanço. »",
                       "「没有大型实验室，是我们的主权 AI 助手工厂在设计、校验并讲述每一次进展。」"),
    "index.carte_blueprint": T("Plans & Architecture", "Plans & Architecture", "Planos e arquitetura", "蓝图与架构"),
    "index.carte_blueprint.descr": T(
        "Les plans ouverts, la cinématique et les choix de conception, publiés pour être critiqués.",
        "Open plans, kinematics and design choices, published to be challenged.",
        "Planos abertos, cinemática e escolhas de projeto, publicados para serem contestados.",
        "公开的图纸、运动学与设计取舍，供人质疑。"),
})

# Compléments du bloc « Quoi / Pour qui / Pourquoi » (4 décembre)
ACCUEIL.update({
    "index.quoi_2_a": T("Aux chercheurs et ingénieurs, pour tester et contribuer aux plans ouverts.",
                        "Researchers and engineers, to test and contribute to the open plans.",
                        "A investigadores e engenheiros, para testar e contribuir com os planos abertos.",
                        "面向研究者与工程师，测试并参与开放图纸。"),
    "index.quoi_2_b": T("Aux personnes touchées par une lésion médullaire, et à leurs proches.",
                        "People affected by a spinal cord injury, and their families.",
                        "Às pessoas afetadas por lesão medular e aos seus familiares.",
                        "面向脊髓损伤者及其家人。"),
    "index.quoi_2_c": T("À tous ceux qui veulent soutenir une technologie accessible et réplicable.",
                        "Everyone who wants to support accessible, replicable technology.",
                        "A todos os que querem apoiar tecnologia acessível e replicável.",
                        "面向所有愿意支持可及、可复制技术的人。"),
    "index.quoi_4_l": T("Mon objectif premier", "My first objective", "O meu primeiro objetivo", "我的首要目标"),
    "index.quoi_4_p": T(
        "Remarcher grâce à cet exosquelette. Je suis mon propre cobaye : je teste sur moi, je mesure, je publie — pour que la solution reste libre et réplicable, notamment pour l'Îlot Intégré à Madagascar.",
        "To walk again with this exoskeleton. I am my own test subject: I test on myself, I measure, I publish — so the solution stays open source and replicable, notably for the Îlot Intégré in Madagascar.",
        "Voltar a andar com este exoesqueleto. Sou o meu próprio cobaya: testo em mim, meço, publico — para que a solução continue open source e replicável, nomeadamente para o Îlot Intégré em Madagáscar.",
        "靠这副外骨骼重新行走。我是自己的受试者：在自己身上试验、测量、公开——让方案保持开源可复制，尤其是用于马达加斯加的 Îlot Intégré。"),
})

# ---------------------------------------------------------------------------
# 7 décembre — réponses aux questions de relecture (Marie-Luce) :
# qui a fait quoi, la mécanique en trois cercles, le plan, les remerciements.
# ---------------------------------------------------------------------------
ACCUEIL.update({
    "index.qui_l": T("Qui a fait quoi", "Who did what", "Quem fez o quê", "谁做了什么"),
    "index.qui_p": T(
        "Les briques scientifiques ne sont pas les miennes : la lecture des signaux musculaires (sEMG) "
        "et la stimulation électrique fonctionnelle (FES) sous 20 ms relèvent du domaine public de la "
        "neuro-ingénierie — les travaux de Miguel Nicolelis (Walk Again, 2014) et de Grégoire Courtine "
        "ont ouvert la voie. Ma contribution est l'assemblage : l'architecture du système ouvert R'ExoIA "
        "(matériel et pilotage par agents embarqués), faite pour être reproduite, et ce site. "
        "— Anton Pontleve, architecte-concepteur.",
        "The scientific building blocks are not mine: muscle-signal reading (sEMG) and functional "
        "electrical stimulation (FES) under 20 ms are public-domain neuro-engineering — the work of "
        "Miguel Nicolelis (Walk Again, 2014) and Grégoire Courtine opened the way. My contribution is "
        "the assembly: the architecture of the open R'ExoIA system (hardware and embedded agent control), "
        "built to be reproduced, and this site. — Anton Pontleve, architect and designer.",
        "As peças científicas não são minhas: a leitura dos sinais musculares (sEMG) e a estimulação "
        "elétrica funcional (FES) abaixo de 20 ms pertencem ao domínio público da neuroengenharia — "
        "os trabalhos de Miguel Nicolelis (Walk Again, 2014) e de Grégoire Courtine abriram o caminho. "
        "Minha contribuição é a montagem: a arquitetura do sistema aberto R'ExoIA (hardware e pilotagem "
        "por agentes embarcados), feita para ser reproduzida, e este site. — Anton Pontleve, arquiteto.",
        "科学基础并非我的成果：肌电信号读取（sEMG）与 20 毫秒以内的功能性电刺激（FES）属于神经工程的"
        "公共领域——Miguel Nicolelis（Walk Again，2014）与 Grégoire Courtine 的工作开辟了道路。"
        "我的贡献是装配：开源系统 R'ExoIA 的架构（硬件与嵌入式智能体控制），可被复制，以及这个网站。"
        "——Anton Pontleve，架构师与设计者。"),

    "index.schema_t": T("Trois cercles, une seule mécanique",
                        "Three circles, one mechanism",
                        "Três círculos, um só mecanismo",
                        "三个圆环，一套机制"),
    "index.schema_s": T("D'où vient le besoin, qui paie la recherche, et où va ce qui marche.",
                        "Where the need comes from, who pays for the research, and where what works goes.",
                        "De onde vem a necessidade, quem paga a pesquisa e para onde vai o que funciona.",
                        "需求从哪里来，谁为研究付钱，有效的部分走向哪里。"),
    "index.sch1_t": T("1. Origine", "1. Origin", "1. Origem", "1. 起源"),
    "index.sch1_p": T(
        "Une mère enseignante spécialisée en Guyane : l'accessibilité là où les grands centres n'arrivent pas. "
        "Puis le déclic du 12 juin 2014 — un patient paraplégique donne le coup d'envoi de la Coupe du monde.",
        "A mother who taught special education in Guiana: accessibility where the big centres never reach. "
        "Then the spark of 12 June 2014 — a paraplegic patient kicks off the World Cup.",
        "Uma mãe professora de educação especial na Guiana: acessibilidade onde os grandes centros não chegam. "
        "Depois, o estalo de 12 de junho de 2014 — um paciente paraplégico dá o pontapé inicial da Copa.",
        "母亲在圭亚那从事特殊教育：在大中心到不了的地方解决可及性问题。然后是 2014 年 6 月 12 日的火花"
        "——一位截瘫患者为世界杯开球。"),
    "index.sch2_t": T("2. Moteur économique", "2. Economic engine", "2. Motor econômico", "2. 经济引擎"),
    "index.sch2_p": T(
        "RealiaStation vend des architectures d'agents IA souverains à des professionnels. "
        "Cette activité finance la R&D libre de R'ExoIA : aucune subvention à attendre, aucun actionnaire à convaincre.",
        "RealiaStation sells sovereign AI-agent architectures to professionals. That work funds free R'ExoIA "
        "R&D: no grant to wait for, no shareholder to convince.",
        "A RealiaStation vende arquiteturas de agentes de IA soberanos a profissionais. Essa atividade financia "
        "a P&D livre do R'ExoIA: nenhum subsídio a esperar, nenhum acionista a convencer.",
        "RealiaStation 向专业人士出售主权 AI 智能体架构。这项业务为 R'ExoIA 的自由研发提供资金："
        "不必等补贴，也不必说服股东。"),
    "index.sch3_t": T("3. Essaimage social", "3. Social spread", "3. Disseminação social", "3. 社会扩散"),
    "index.sch3_p": T(
        "Ce qui fonctionne part à L'Îlot Intégré, à Madagascar : une ONG autonome qui réplique le modèle "
        "dans un pays francophone sous-équipé.",
        "What works travels to L'Îlot Intégré in Madagascar: an autonomous NGO replicating the model in an "
        "under-equipped French-speaking country.",
        "O que funciona vai para o Îlot Intégré, em Madagascar: uma ONG autônoma que replica o modelo num "
        "país francófono desequipado.",
        "行之有效的部分走向马达加斯加的 L'Îlot Intégré：一个独立运作的非政府组织，"
        "在设备匮乏的法语国家复制这一模式。"),
    "index.schema_note": T(
        "Le même argent fait trois choses : il paie les gens qui construisent, il prouve que le modèle tient "
        "debout, et il laisse derrière lui des plans libres.",
        "The same money does three things: it pays the people who build, it proves the model stands, and it "
        "leaves free plans behind.",
        "O mesmo dinheiro faz três coisas: paga quem constrói, prova que o modelo se sustenta e deixa planos "
        "livres atrás de si.",
        "同一笔钱做三件事：支付建造者，证明模式站得住，并留下自由图纸。"),

    "index.acte3_badge": T("Phase 1 — en cours", "Phase 1 — under way", "Fase 1 — em curso", "第一阶段——进行中"),

    "plan.titre": T("Plan du site", "Site map", "Mapa do site", "网站地图"),
    "plan.lead": T("Toutes les pages, rangées par usage. Aucune n'est un cul-de-sac.",
                   "Every page, sorted by use. None is a dead end.",
                   "Todas as páginas, organizadas por uso. Nenhuma é beco sem saída.",
                   "所有页面，按用途排列。没有死胡同。"),
    "plan.g1": T("Comprendre le projet", "Understand the project", "Entender o projeto", "了解项目"),
    "plan.g2": T("La technique", "The engineering", "A técnica", "技术"),
    "plan.g3": T("Passer à l'acte", "Take action", "Passar à ação", "采取行动"),
    "plan.aide": T("Vous cherchez une page précise ? Ce plan donne aussi les titres réels de chaque page.",
                   "Looking for a specific page? This map also gives each page's real title.",
                   "Procura uma página específica? Este mapa traz também o título real de cada página.",
                   "在找某一页？这张地图也列出每一页的真实标题。"),

    "merci.titre": T("Remerciements", "Acknowledgements", "Agradecimentos", "致谢"),
    "merci.lead": T("Un projet ouvert ne s'écrit jamais seul.",
                    "An open project is never written alone.",
                    "Um projeto aberto nunca se escreve sozinho.",
                    "开放的项目从不是一个人写成的。"),
    "merci.p1": T(
        "Marie-Luce, qui a relu le site ligne à ligne, sans complaisance. C'est elle qui a demandé les trois "
        "actes visibles, le plan du site et cette page — et qui a osé dire qu'un paragraphe tombait comme un "
        "cheveu dans la soupe. Ses remarques ont rendu le manifeste lisible.",
        "Marie-Luce, who read the site line by line, without flattery. She asked for the three visible acts, "
        "the site map and this page — and dared to say when a paragraph landed out of nowhere. Her remarks "
        "made the manifesto readable.",
        "Marie-Luce, que releu o site linha por linha, sem condescendência. Foi ela que pediu os três atos "
        "visíveis, o mapa do site e esta página — e que ousou dizer quando um parágrafo caía do nada. "
        "As suas observações tornaram o manifesto legível.",
        "Marie-Luce，她逐行审读了网站，毫无客套。正是她要求让三幕可见、制作网站地图和这一页，"
        "也是她敢说某段话来得莫名其妙。她的意见让宣言变得可读。"),
    "merci.p2": T(
        "Miguel Nicolelis et Grégoire Courtine, dont les travaux sur l'interface cerveau-moelle et la "
        "stimulation électrique ont montré que la marche assistée n'était pas une fiction.",
        "Miguel Nicolelis and Grégoire Courtine, whose work on the brain-spine interface and electrical "
        "stimulation showed that assisted walking was not fiction.",
        "Miguel Nicolelis e Grégoire Courtine, cujos trabalhos sobre a interface cérebro-medula e a "
        "estimulação elétrica mostraram que a marcha assistida não era ficção.",
        "Miguel Nicolelis 与 Grégoire Courtine：他们在脑—脊髓接口与电刺激方面的研究证明，"
        "辅助行走并非虚构。"),
    "merci.p3": T(
        "Les outils libres qui font tourner la station : llama.cpp, les modèles Qwen, three.js, et les "
        "agents qui écrivent ce site avec moi.",
        "The free tools that keep the station running: llama.cpp, the Qwen models, three.js, and the agents "
        "that write this site with me.",
        "As ferramentas livres que fazem a estação funcionar: llama.cpp, os modelos Qwen, three.js, e os "
        "agentes que escrevem este site comigo.",
        "让工作站运转的自由工具：llama.cpp、Qwen 模型、three.js，以及与我一同编写本网站的智能体。"),
    "merci.fin": T(
        "Cette page reste ouverte : les noms s'ajoutent au fur et à mesure, avec l'accord des personnes citées.",
        "This page stays open: names are added as we go, with the agreement of the people named.",
        "Esta página fica aberta: os nomes são acrescentados aos poucos, com o acordo das pessoas citadas.",
        "这一页保持开放：名字会陆续加入，并经被提及者同意。"),
})

# ---------------------------------------------------------------------------
# 7 décembre — programmes d'affiliation réels (Amazon Partenaires rexoia-21,
# GitHub Sponsors realArchy). Les mentions légales sont imposées par le
# contrat Amazon : elles doivent rester mot pour mot.
# ---------------------------------------------------------------------------
ACCUEIL.update({
    "commun.amazon_mention": T(
        "En tant que Partenaire Amazon, R'ExoIA réalise un bénéfice sur les achats "
        "remplissant les conditions requises.",
        "As an Amazon Associate, R'ExoIA earns from qualifying purchases.",
        "Como Associado da Amazon, o R'ExoIA recebe por compras qualificadas.",
        "作为亚马逊联盟成员，R'ExoIA 从符合条件的购买中获得收益。"),
    "commun.sponsors_note": T(
        "GitHub Sponsors : don récurrent, sans frais de plateforme — 100 % reversé au projet.",
        "GitHub Sponsors: recurring donation, no platform fee — 100% goes to the project.",
        "GitHub Sponsors: doação recorrente, sem taxa de plataforma — 100% vai para o projeto.",
        "GitHub Sponsors：定期捐赠，无平台手续费——100% 用于项目。"),
})

ACCUEIL.update({
    "merci.r1": T("Relecture du site", "Site review", "Revisão do site", "网站审读"),
    "merci.r2": T("Travaux fondateurs", "Foundational work", "Trabalhos fundadores", "奠基性工作"),
    "merci.r3": T("Outils libres", "Free tools", "Ferramentas livres", "自由工具"),
})

#: Le mur des remerciements. Une ligne par personne ou par collectif cité :
#: (nom, clé du rôle, clé du texte, lien facultatif). Ajouter un nom = ajouter
#: une ligne ici — rien d'autre à toucher, la page se reconstruit seule.
MERCI_MEMBRES = [
    ("Marie-Luce", "merci.r1", "merci.p1", ""),
    ("Miguel Nicolelis & Grégoire Courtine", "merci.r2", "merci.p2", ""),
    ("llama.cpp · Qwen · three.js · Hermes Agent", "merci.r3", "merci.p3", ""),
]
