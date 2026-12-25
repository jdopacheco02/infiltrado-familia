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

# Cola aqui a tua lista de perguntas (incluindo as 100 que já copiaste)
PERGUNTAS = [
    {"pergunta": "Prato português mais sobrevalorizado?", "pista": "É uma comida portuguesa"},
    {"pergunta": "Ingrediente que devia ser proibido na pizza?", "pista": "É um ingrediente ou comida"},
    {"pergunta": "Comida que toda a gente adora mas tu detestas?", "pista": "É uma comida"},
    {"pergunta": "Pior bebida que já provaste?", "pista": "É uma bebida"},
    {"pergunta": "A partir de que idade se é 'velho'?", "pista": "É uma idade / número"},
    {"pergunta": "Máximo em euros a pagar por um jantar?", "pista": "É um valor em euros"},
    {"pergunta": "Minutos máximos de atraso antes de ir embora?", "pista": "É um número de minutos"},
    {"pergunta": "Máximo em euros que emprestavas a um amigo?", "pista": "É um valor em euros"},
    {"pergunta": "Quantas vezes por semana é normal mudar os lençóis?", "pista": "É um número"},
    {"pergunta": "Idade ideal para sair de casa dos pais?", "pista": "É uma idade / número"},
    {"pergunta": "Profissão mais bem paga demais para o que faz?", "pista": "É uma profissão"},
    {"pergunta": "Pior profissão para se ter?", "pista": "É uma profissão"},
    {"pergunta": "Pior tarefa doméstica de todas?", "pista": "É uma tarefa de casa"},
    {"pergunta": "Pior prenda que se pode dar no Natal?", "pista": "É um objeto / presente"},
    {"pergunta": "Rede social mais inútil?", "pista": "É uma rede social ou app"},
    {"pergunta": "Celebridade que não consegues suportar?", "pista": "É o nome de alguém famoso"},
    {"pergunta": "Apresentador de TV mais irritante?", "pista": "É o nome de alguém famoso"},
    {"pergunta": "Filme famoso que achaste uma seca?", "pista": "É o nome de um filme"},
    {"pergunta": "Série que nunca acabaste de tão má?", "pista": "É o nome de uma série"},
    {"pergunta": "Cidade onde nunca morarias?", "pista": "É o nome de uma cidade"},
    {"pergunta": "País para onde nunca viajarias?", "pista": "É o nome de um país"},
    {"pergunta": "Peça de roupa que devia ser proibida?", "pista": "É uma peça de roupa"},
    {"pergunta": "Cor mais feia para um carro?", "pista": "É uma cor"},
    {"pergunta": "Pior mês do ano?", "pista": "É um mês do ano"},
    {"pergunta": "Pior dia da semana?", "pista": "É um dia da semana"},
    {"pergunta": "Animal mais irritante que existe?", "pista": "É um animal"},
    {"pergunta": "Divisão da casa mais chata de limpar?", "pista": "É uma divisão da casa"},
    {"pergunta": "Loja onde se gasta dinheiro sem precisar?", "pista": "É o nome de uma loja"},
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