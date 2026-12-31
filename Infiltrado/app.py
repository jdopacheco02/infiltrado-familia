import os
import random
import threading
import time
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "infiltrado-familia-2026")
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="threading",
    ping_timeout=60,
    ping_interval=15,
)

PERGUNTAS = [
    # --- PARTE 1: NOME DE UM JOGADOR (1 a 100) ---
    # Hábitos e dia a dia
    {"pergunta": "Quem demora mais tempo a arranjar-se para sair?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem perde sempre as chaves, a carteira ou o telemóvel?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer do aniversário de alguém importante?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem adormece mais rápido a ver um filme no sofá?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem sempre a casa ou o quarto mais desarrumado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais maníaco das limpezas e da arrumação?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem põe mais alarmes de manhã e mesmo assim não acorda?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo na casa de banho?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem acorda com pior humor?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de sair de casa de chinelos e meias sem vergonha?", "pista": "É o nome de um jogador"},

    # Viagens, carro e atrasos
    {"pergunta": "Quem chega sempre atrasado a todo o lado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o pior condutor do grupo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais refila quando outra pessoa está a conduzir?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se perder mesmo com o GPS ligado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem leva sempre uma mala enorme para uma viagem de dois dias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de perder um voo ou comboio?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem adormece sempre nas viagens de carro?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem quer sempre escolher a música no carro?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o melhor para planear umas férias do início ao fim?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de deixar o carro quase sem combustível na reserva?", "pista": "É o nome de um jogador"},

    # Comida e bebida
    {"pergunta": "Quem é o que come mais?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais esquisito para comer?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem cozinha melhor?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de queimar até água a ferver?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo a escolher o que pedir num restaurante?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se queixa mais vezes do serviço ou da comida no restaurante?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a comer os restos dos pratos dos outros?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de pedir sobremesa mesmo depois de dizer que está cheio?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais viciado em café?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fica mais engraçado depois de dois copos?", "pista": "É o nome de um jogador"},

    # Dinheiro e compras
    {"pergunta": "Quem é o mais forreta do grupo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem gasta dinheiro em mais coisas inúteis?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ficar rico primeiro?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a pedir a conta dividida ao cêntimo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de cair num esquema ou promoção falsa na internet?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem passa mais tempo a comparar preços antes de comprar algo simples?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais generoso com prendas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer de pagar uma subscrição que já não usa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem ia gastar o prémio do Euromilhões mais depressa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o melhor a regatear preços?", "pista": "É o nome de um jogador"},

    # Sobrevivência e situações extremas
    {"pergunta": "Quem morria primeiro num apocalipse zombie?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem sobrevivia mais tempo numa ilha deserta?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ser preso por uma estupidez sem querer?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem era o primeiro a trair o grupo para se salvar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que entra em pânico mais depressa numa emergência?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem mais hipóteses de sobreviver a um filme de terror?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ir ver o barulho estranho na cave à noite?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem mantinha a calma numa situação de perigo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem era o mais inútil a montar uma tenda de campismo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais grita se vir uma barata ou uma aranha?", "pista": "É o nome de um jogador"},

    # Telemóvel e tecnologia
    {"pergunta": "Quem passa mais tempo colado ao telemóvel?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo a responder às mensagens?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem manda os áudios mais compridos (verdadeiros podcasts)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem sempre a bateria do telemóvel abaixo dos 10%?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de mandar uma mensagem para o grupo errado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tira mais fotografias e selfies?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de partir o ecrã do telemóvel logo na primeira semana?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais percebe de informática e resolve os problemas técnicos?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem mais separadores abertos no browser ou mais notificações por ler?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de cair no vício do TikTok ou Reels às 3 da manhã?", "pista": "É o nome de um jogador"},

    # Vida social e festas
    {"pergunta": "Quem é o mais fofoqueiro do grupo (sabe sempre tudo primeiro)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de fazer amigos novos numa fila de supermercado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a querer ir embora da festa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o último a abandonar a festa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem inventa as piores desculpas para desmarcar planos?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de contar a mesma história duas vezes na mesma noite?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem dança pior (mas acha que dança bem)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais competitivo nos jogos de tabuleiro ou cartas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o pior a perder?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de começar a cantar karaoke sem ninguém pedir?", "pista": "É o nome de um jogador"},

    # Humor, personalidade e manias
    {"pergunta": "Quem é o mais dramático do grupo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais teimoso (nunca admite que está errado)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se ri nas piores alturas possíveis?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem chora mais facilmente a ver filmes?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o melhor a mentir neste jogo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o pior a mentir (fica logo nervoso ou a rir)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais distraído (vive no mundo da lua)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais sarcástico?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais refila por pequenas coisas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é a pessoa mais calma e paciente do grupo?", "pista": "É o nome de um jogador"},

    # Trabalho, escola e preguiça
    {"pergunta": "Quem deixa sempre tudo para a última hora?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais preguiçoso ao domingo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais trabalhador e focado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ficar a ver vídeos em vez de trabalhar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o melhor para pedir um conselho sério?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o pior para guardar um segredo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem mais dificuldade em dizer 'não'?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se inscrever no ginásio em janeiro e desistir em fevereiro?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais fala em começar uma dieta na segunda-feira?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais desorganizado com papéis e compromissos?", "pista": "É o nome de um jogador"},

    # Futuro, fama e absurdos
    {"pergunta": "Quem é o mais provável de aparecer num reality show?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ir viver para outro país de repente?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ficar famoso por um vídeo viral sem querer?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem era capaz de adotar cinco cães ou gatos num só ano?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de tropeçar num chão completamente liso?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de chamar alguém pelo nome errado em público?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que fala mais sozinho ou com os animais?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de acreditar em teorias da conspiração?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem ganhava se todos entrassem no Big Brother?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer do próprio nome num momento de nervosismo?", "pista": "É o nome de um jogador"},

    # --- PARTE 2: PERGUNTAS GERAIS NOVAS (101 a 200) ---
    # Comida e bebida
    {"pergunta": "Melhor sobremesa portuguesa de sempre?", "pista": "É um doce ou sobremesa"},
    {"pergunta": "Acompanhamento indispensável num bom bife?", "pista": "É uma comida / acompanhamento"},
    {"pergunta": "Qual é o melhor sabor de gelado?", "pista": "É um sabor de gelado"},
    {"pergunta": "Pior fruta que existe?", "pista": "É uma fruta"},
    {"pergunta": "Melhor coisa para comer ao pequeno-almoço ao fim de semana?", "pista": "É uma comida"},
    {"pergunta": "O que nunca pode faltar num churrasco?", "pista": "É uma comida ou bebida"},
    {"pergunta": "Qual é o melhor salgado português?", "pista": "É um salgado / petisco"},
    {"pergunta": "Pior sopa de sempre?", "pista": "É uma sopa"},
    {"pergunta": "Melhor snack para comer a ver um filme?", "pista": "É um snack / comida"},
    {"pergunta": "Bebida indispensável num jantar de festa?", "pista": "É uma bebida"},
    {"pergunta": "Melhor marca de chocolates ou bolachas?", "pista": "É uma marca / doce"},
    {"pergunta": "O que nunca se deve aquecer no micro-ondas?", "pista": "É uma comida"},

    # Números, tempos e valores
    {"pergunta": "Quantas horas de sono são o ideal para ti?", "pista": "É um número de horas"},
    {"pergunta": "Quanto é o máximo razoável a pagar por um café em Portugal?", "pista": "É um valor em euros"},
    {"pergunta": "Quantos dias são o mínimo ideal para umas férias de verão?", "pista": "É um número de dias"},
    {"pergunta": "Qual é o salário mensal mínimo para se viver confortavelmente sozinho?", "pista": "É um valor em euros"},
    {"pergunta": "A partir de que horas já é tarde demais para ligar a alguém?", "pista": "É uma hora do dia"},
    {"pergunta": "Qual é a hora ideal para jantar?", "pista": "É uma hora do dia"},
    {"pergunta": "Quantos quilómetros aguentas caminhar sem reclamar?", "pista": "É um número"},
    {"pergunta": "Com que idade deve alguém ter o primeiro telemóvel?", "pista": "É uma idade / número"},
    {"pergunta": "Máximo em euros a dar numa prenda de aniversário de um amigo?", "pista": "É um valor em euros"},
    {"pergunta": "Quantas vezes por semana é ideal ir ao ginásio ou treinar?", "pista": "É um número"},
    {"pergunta": "Qual é o máximo de minutos que aceitas esperar numa fila de restaurante?", "pista": "É um número de minutos"},
    {"pergunta": "Quantos graus são a temperatura perfeita de verão?", "pista": "É um número de graus"},

    # Lugares e viagens
    {"pergunta": "Melhor cidade de Portugal para visitar num fim de semana?", "pista": "É uma cidade portuguesa"},
    {"pergunta": "País que toda a gente devia visitar pelo menos uma vez?", "pista": "É um país"},
    {"pergunta": "Melhor região ou ilha de Portugal para passar férias?", "pista": "É um local em Portugal"},
    {"pergunta": "Pior sítio para ter um primeiro encontro?", "pista": "É um lugar"},
    {"pergunta": "Melhor sítio para fugir num dia de chuva?", "pista": "É um lugar"},
    {"pergunta": "O sítio mais chato onde já tiveste de esperar muito tempo?", "pista": "É um lugar"},
    {"pergunta": "Destino de sonho para a lua de mel?", "pista": "É um país ou destino"},
    {"pergunta": "Qual é o monumento mais bonito do mundo?", "pista": "É um monumento / lugar"},
    {"pergunta": "Melhor sítio dentro de casa para passar o domingo?", "pista": "É uma divisão ou sítio da casa"},
    {"pergunta": "O lugar onde se gasta dinheiro mais rápido?", "pista": "É um lugar"},

    # Cultura pop, TV e música
    {"pergunta": "Melhor programa de televisão português de sempre?", "pista": "É um programa de TV"},
    {"pergunta": "Música portuguesa que toda a gente sabe cantar de cor?", "pista": "É uma música"},
    {"pergunta": "Banda ou cantor português mais icónico?", "pista": "É um artista / banda"},
    {"pergunta": "Melhor desenho animado da tua infância?", "pista": "É um desenho animado"},
    {"pergunta": "Personagem de filme ou série com quem te identificas mais?", "pista": "É uma personagem"},
    {"pergunta": "Superpoder que escolhias ter sem pensar duas vezes?", "pista": "É um superpoder"},
    {"pergunta": "Jogo de tabuleiro ou cartas que causa mais discussões?", "pista": "É um jogo"},
    {"pergunta": "Melhor filme de comédia de sempre?", "pista": "É um filme"},
    {"pergunta": "Qual é o clube de futebol com os adeptos mais chatos?", "pista": "É um clube de futebol"},
    {"pergunta": "App que abres mais vezes por dia no telemóvel?", "pista": "É uma app"},

    # Objetos e tecnologia
    {"pergunta": "Objeto indispensável se ficasses preso numa ilha deserta?", "pista": "É um objeto"},
    {"pergunta": "Invenção humana mais importante de sempre?", "pista": "É uma invenção / objeto"},
    {"pergunta": "Eletrodoméstico que mais faz falta quando avaria?", "pista": "É um eletrodoméstico"},
    {"pergunta": "Objeto que perdes mais vezes em casa?", "pista": "É um objeto"},
    {"pergunta": "Primeira coisa que salvas se a casa estiver a arder?", "pista": "É um objeto"},
    {"pergunta": "Marca de carros mais sobrevalorizada?", "pista": "É uma marca de carros"},
    {"pergunta": "Acessório de verão indispensável?", "pista": "É um objeto / acessório"},
    {"pergunta": "Coisa mais irritante de fazer no computador ou telemóvel?", "pista": "É uma ação / problema"},
    {"pergunta": "Qual é o som mais irritante do mundo?", "pista": "É um som"},
    {"pergunta": "Melhor cheiro do mundo?", "pista": "É um cheiro / coisa"},

    # Hábitos, vida e opiniões
    {"pergunta": "Pior hábito que uma pessoa pode ter à mesa?", "pista": "É um hábito / comportamento"},
    {"pergunta": "A coisa mais irritante no trânsito?", "pista": "É uma situação no trânsito"},
    {"pergunta": "Pior época do ano?", "pista": "É uma estação ou época"},
    {"pergunta": "Melhor feriado do ano em Portugal?", "pista": "É um feriado / data festiva"},
    {"pergunta": "Coisa mais difícil de fazer quando se acorda cedo?", "pista": "É uma tarefa / ação"},
    {"pergunta": "Qual é o melhor desporto para ver na TV?", "pista": "É um desporto"},
    {"pergunta": "Qual é o desporto mais secante de ver na TV?", "pista": "É um desporto"},
    {"pergunta": "Pior disciplina na escola?", "pista": "É uma disciplina escolar"},
    {"pergunta": "Melhor disciplina na escola?", "pista": "É uma disciplina escolar"},
    {"pergunta": "A desculpa mais clássica para chegar atrasado?", "pista": "É uma desculpa"},

    # Animais e natureza
    {"pergunta": "Melhor animal de estimação?", "pista": "É um animal"},
    {"pergunta": "Animal mais fofo do planeta?", "pista": "É um animal"},
    {"pergunta": "Animal mais perigoso ou assustador para ti?", "pista": "É um animal"},
    {"pergunta": "Inseto que devia deixar de existir?", "pista": "É um inseto"},
    {"pergunta": "Melhor flor ou planta para ter em casa?", "pista": "É uma flor ou planta"},
    {"pergunta": "O pior tipo de meteorologia?", "pista": "É um estado do tempo"},

    # Profissões e competências
    {"pergunta": "Profissão mais respeitada pela sociedade?", "pista": "É uma profissão"},
    {"pergunta": "Profissão que querias ter quando eras criança?", "pista": "É uma profissão"},
    {"pergunta": "Competência que toda a gente devia aprender na escola?", "pista": "É uma competência / saber"},
    {"pergunta": "Pior tarefa num escritório ou trabalho?", "pista": "É uma tarefa"},
    {"pergunta": "Coisa mais difícil de montar em casa?", "pista": "É um móvel / objeto"},
    {"pergunta": "O que nunca se deve fazer numa entrevista de emprego?", "pista": "É uma atitude / ação"},

    # Compras, estilo e casa
    {"pergunta": "Peça de roupa mais confortável de todas?", "pista": "É uma peça de roupa"},
    {"pergunta": "Tendência de moda que não percebes nada?", "pista": "É uma peça ou tendência de moda"},
    {"pergunta": "Melhor cor para pintar as paredes de um quarto?", "pista": "É uma cor"},
    {"pergunta": "Pior cor para vestir num casamento?", "pista": "É uma cor"},
    {"pergunta": "Coisa que compras sempre no supermercado mesmo sem estar na lista?", "pista": "É um produto"},
    {"pergunta": "Marca que te desiludiu completamente?", "pista": "É uma marca"},
    {"pergunta": "Móvel mais importante de uma sala?", "pista": "É um móvel"},
    {"pergunta": "Melhor prenda para dar a quem já tem tudo?", "pista": "É um presente / experiência"},

    # Situações hipotéticas e curiosidades
    {"pergunta": "Se pudesses viajar no tempo, a que época ias?", "pista": "É uma época histórica"},
    {"pergunta": "Se ganhasses um milhão de euros, o que compravas primeiro?", "pista": "É uma coisa / bem"},
    {"pergunta": "Se tivesses de comer apenas uma comida o resto da vida, qual era?", "pista": "É uma comida"},
    {"pergunta": "Qual é o idioma mais bonito de ouvir?", "pista": "É um idioma"},
    {"pergunta": "Qual é o idioma mais difícil de aprender?", "pista": "É um idioma"},
    {"pergunta": "Um talento inútil que gostavas de ter?", "pista": "É uma habilidade"},
    {"pergunta": "A pior coisa para acontecer antes de uma viagem?", "pista": "É um problema / acontecimento"},
    {"pergunta": "A pior coisa para esquecer em casa ao sair?", "pista": "É um objeto"},
    {"pergunta": "O melhor elogio que se pode receber?", "pista": "É uma qualidade / elogio"},
    {"pergunta": "Maior medo comum entre adultos?", "pista": "É um medo"},
    {"pergunta": "Fobia mais estranha que conheces?", "pista": "É uma fobia / medo"},
    {"pergunta": "Tradição de Natal mais importante em Portugal?", "pista": "É uma tradição"},
    {"pergunta": "Melhor sítio para ver o pôr do sol?", "pista": "É um lugar / paisagem"},
    {"pergunta": "Instrumento musical mais irritante se tocado por um principiante?", "pista": "É um instrumento musical"},
    {"pergunta": "Qual é a melhor década da música?", "pista": "É uma década (ex.: anos 80)"},
    {"pergunta": "Qual é a palavra portuguesa mais engraçada?", "pista": "É uma palavra"},
]

# Estado do jogo em memória
estado = {
    "fase": "LOBBY",  # LOBBY, RESPOSTAS, BLOQUEIO, VOTACAO, RESULTADO, FIM
    "jogadores": {},  # sid: {"nome": str, "vivo": bool, "impostor": bool}
    "perguntas_restantes": [],
    "ronda": 0,
    "pergunta_atual": None,
    "respostas": {},  # sid: str
    "votos": {},      # sid_votante: sid_alvo
    "ultimo_resultado": None,
    "vencedor": None,
}

lock = threading.Lock()


def jogadores_vivos():
    return {sid: p for sid, p in estado["jogadores"].items() if p["vivo"]}


def serializar_tv():
    vivos = jogadores_vivos()
    lista_jogadores = [
        {
            "id": sid,
            "nome": p["nome"],
            "vivo": p["vivo"],
            "respondeu": sid in estado["respostas"],
            "votou": sid in estado["votos"],
        }
        for sid, p in estado["jogadores"].items()
    ]
    respostas_publicas = []
    if estado["fase"] in ("BLOQUEIO", "VOTACAO", "RESULTADO", "FIM"):
        for sid, resp in estado["respostas"].items():
            if sid in estado["jogadores"]:
                respostas_publicas.append(
                    {"nome": estado["jogadores"][sid]["nome"], "texto": resp}
                )
        random.Random(estado["ronda"]).shuffle(respostas_publicas)

    return {
        "fase": estado["fase"],
        "ronda": estado["ronda"],
        "jogadores": lista_jogadores,
        "total_vivos": len(vivos),
        "pergunta": (
            estado["pergunta_atual"]["pergunta"]
            if estado["fase"] in ("BLOQUEIO", "VOTACAO", "RESULTADO", "FIM")
            and estado["pergunta_atual"]
            else None
        ),
        "respostas": respostas_publicas,
        "resultado": estado["ultimo_resultado"],
        "vencedor": estado["vencedor"],
    }


def enviar_estado_tv():
    socketio.emit("estado_tv", serializar_tv())


def enviar_estado_jogador(sid):
    p = estado["jogadores"].get(sid)
    if not p:
        return
    vivos = [
        {"id": other_sid, "nome": other["nome"]}
        for other_sid, other in estado["jogadores"].items()
        if other["vivo"] and other_sid != sid
    ]
    payload = {
        "fase": estado["fase"],
        "nome": p["nome"],
        "vivo": p["vivo"],
        "impostor": p["impostor"] if estado["fase"] == "FIM" else None,
        "ja_respondeu": sid in estado["respostas"],
        "ja_votou": sid in estado["votos"],
        "alvos": vivos,
        "vencedor": estado["vencedor"],
        "resultado": estado["ultimo_resultado"],
    }
    if estado["fase"] == "RESPOSTAS" and p["vivo"] and estado["pergunta_atual"]:
        if p["impostor"]:
            payload["papel"] = "IMPOSTOR"
            payload["texto"] = estado["pergunta_atual"]["pista"]
        else:
            payload["papel"] = "INOCENTE"
            payload["texto"] = estado["pergunta_atual"]["pergunta"]
    socketio.emit("estado_jogador", payload, to=sid)


def atualizar_todos():
    enviar_estado_tv()
    for sid in list(estado["jogadores"].keys()):
        enviar_estado_jogador(sid)


def iniciar_nova_ronda(escolher_impostor=False):
    if not estado["perguntas_restantes"]:
        estado["perguntas_restantes"] = PERGUNTAS.copy()
        random.shuffle(estado["perguntas_restantes"])

    estado["pergunta_atual"] = estado["perguntas_restantes"].pop()
    estado["ronda"] += 1
    estado["respostas"] = {}
    estado["votos"] = {}
    estado["ultimo_resultado"] = None
    estado["fase"] = "RESPOSTAS"

    if escolher_impostor:
        for p in estado["jogadores"].values():
            p["vivo"] = True
            p["impostor"] = False
        sids = list(estado["jogadores"].keys())
        impostor_sid = random.choice(sids)
        estado["jogadores"][impostor_sid]["impostor"] = True


def contagem_bloqueio_votacao(ronda_alvo):
    for seg in range(5, 0, -1):
        with lock:
            if estado["fase"] != "BLOQUEIO" or estado["ronda"] != ronda_alvo:
                return
        socketio.emit("contagem", {"segundos": seg})
        time.sleep(1)

    with lock:
        if estado["fase"] == "BLOQUEIO" and estado["ronda"] == ronda_alvo:
            estado["fase"] = "VOTACAO"
            atualizar_todos()


@app.route("/")
def player_page():
    return render_template("player.html")


@app.route("/tv")
def tv_page():
    return render_template("tv.html")


@socketio.on("ligar_tv")
def on_ligar_tv():
    enviar_estado_tv()


@socketio.on("entrar")
def on_entrar(data):
    nome = (data.get("nome") or "").strip()[:20]
    if not nome:
        emit("erro", {"msg": "Escreve o teu nome primeiro."})
        return

    with lock:
        # Procura se já existe um jogador com este nome (para reconexão)
        sid_antigo = None
        for s, p in estado["jogadores"].items():
            if p["nome"].lower() == nome.lower():
                sid_antigo = s
                break

        if sid_antigo is not None:
            # Transfere o estado do sid antigo para o novo sem perder nada
            if sid_antigo != request.sid:
                estado["jogadores"][request.sid] = estado["jogadores"].pop(sid_antigo)
                if sid_antigo in estado["respostas"]:
                    estado["respostas"][request.sid] = estado["respostas"].pop(sid_antigo)
                if sid_antigo in estado["votos"]:
                    estado["votos"][request.sid] = estado["votos"].pop(sid_antigo)
                for votante, alvo in list(estado["votos"].items()):
                    if alvo == sid_antigo:
                        estado["votos"][votante] = request.sid
            enviar_estado_tv()
            enviar_estado_jogador(request.sid)
            return

        # Jogador novo só pode entrar no LOBBY
        if estado["fase"] != "LOBBY":
            emit("erro", {"msg": "O jogo já começou. Espera pela próxima partida."})
            return

        estado["jogadores"][request.sid] = {
            "nome": nome,
            "vivo": True,
            "impostor": False,
        }
        atualizar_todos()


@socketio.on("comecar_jogo")
def on_comecar_jogo():
    with lock:
        if len(estado["jogadores"]) < 3:
            emit("erro", {"msg": "Precisam de pelo menos 3 jogadores para começar."})
            return
        estado["ronda"] = 0
        estado["vencedor"] = None
        estado["perguntas_restantes"] = PERGUNTAS.copy()
        random.shuffle(estado["perguntas_restantes"])
        iniciar_nova_ronda(escolher_impostor=True)
        atualizar_todos()


@socketio.on("enviar_resposta")
def on_enviar_resposta(data):
    texto = (data.get("texto") or "").strip()[:120]
    if not texto:
        return
    with lock:
        sid = request.sid
        p = estado["jogadores"].get(sid)
        if not p or not p["vivo"] or estado["fase"] != "RESPOSTAS":
            return
        estado["respostas"][sid] = texto
        vivos = jogadores_vivos()
        if all(v_sid in estado["respostas"] for v_sid in vivos):
            estado["fase"] = "BLOQUEIO"
            ronda_atual = estado["ronda"]
            atualizar_todos()
            socketio.start_background_task(contagem_bloqueio_votacao, ronda_atual)
        else:
            # Só atualiza a TV e quem acabou de responder
            enviar_estado_tv()
            enviar_estado_jogador(sid)


@socketio.on("enviar_voto")
def on_enviar_voto(data):
    alvo_sid = data.get("alvo")
    with lock:
        sid = request.sid
        p = estado["jogadores"].get(sid)
        if not p or not p["vivo"] or estado["fase"] != "VOTACAO":
            return
        if alvo_sid not in jogadores_vivos() or alvo_sid == sid:
            return
        estado["votos"][sid] = alvo_sid

        vivos = jogadores_vivos()
        if all(v_sid in estado["votos"] for v_sid in vivos):
            # Contagem anónima dos votos
            contagem = {v_sid: 0 for v_sid in vivos}
            for escolhido in estado["votos"].values():
                if escolhido in contagem:
                    contagem[escolhido] += 1

            max_votos = max(contagem.values())
            mais_votados = [k for k, v in contagem.items() if v == max_votos]

            tabela_votos = sorted(
                [
                    {"nome": estado["jogadores"][k]["nome"], "votos": v}
                    for k, v in contagem.items()
                ],
                key=lambda x: x["votos"],
                reverse=True,
            )

            if len(mais_votados) > 1:
                estado["ultimo_resultado"] = {
                    "empate": True,
                    "eliminado": None,
                    "era_impostor": False,
                    "tabela_votos": tabela_votos,
                }
                estado["fase"] = "RESULTADO"
            else:
                elim_sid = mais_votados[0]
                elim_jog = estado["jogadores"][elim_sid]
                elim_jog["vivo"] = False
                era_impostor = elim_jog["impostor"]

                estado["ultimo_resultado"] = {
                    "empate": False,
                    "eliminado": elim_jog["nome"],
                    "era_impostor": era_impostor,
                    "tabela_votos": tabela_votos,
                }

                if era_impostor:
                    estado["vencedor"] = "FAMILIA"
                    estado["fase"] = "FIM"
                else:
                    restantes = jogadores_vivos()
                    if len(restantes) <= 2:
                        impostor_nome = next(
                            (
                                j["nome"]
                                for j in estado["jogadores"].values()
                                if j["impostor"]
                            ),
                            "?",
                        )
                        estado["ultimo_resultado"]["impostor_nome"] = impostor_nome
                        estado["vencedor"] = "IMPOSTOR"
                        estado["fase"] = "FIM"
                    else:
                        estado["fase"] = "RESULTADO"
            atualizar_todos()
        else:
            # Só atualiza a TV e quem acabou de votar
            enviar_estado_tv()
            enviar_estado_jogador(sid)


@socketio.on("proxima_ronda")
def on_proxima_ronda():
    with lock:
        if estado["fase"] == "RESULTADO":
            iniciar_nova_ronda(escolher_impostor=False)
            atualizar_todos()


@socketio.on("reiniciar")
def on_reiniciar():
    with lock:
        estado["fase"] = "LOBBY"
        estado["ronda"] = 0
        estado["pergunta_atual"] = None
        estado["respostas"] = {}
        estado["votos"] = {}
        estado["ultimo_resultado"] = None
        estado["vencedor"] = None
        for p in estado["jogadores"].values():
            p["vivo"] = True
            p["impostor"] = False
        atualizar_todos()


@socketio.on("disconnect")
def on_disconnect():
    with lock:
        sid = request.sid
        if sid in estado["jogadores"]:
            # Só remove do jogo se ainda estiver no LOBBY.
            # Durante a partida, NÃO elimina o jogador — fica à espera que reconecte.
            if estado["fase"] == "LOBBY":
                del estado["jogadores"][sid]
                atualizar_todos()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host="0.0.0.0", port=port, debug=False)
