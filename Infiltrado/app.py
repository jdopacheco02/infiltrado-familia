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
    # --- PARTE 1: NOME DE UM JOGADOR — PICARDIA LEVE (1 a 100) ---
    # Teimosia, ego e manias (1-10)
    {"pergunta": "Quem aqui acha que tem sempre razão mesmo sem ir confirmar ao Google?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais teimoso do grupo numa discussão banal?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais difícil de convencer a mudar de ideias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo a admitir que se enganou num caminho?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais refila quando as coisas não saem à sua maneira?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem mais manias estranhas que tenta disfarçar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais dramático quando apanha uma simples constipação?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem leva mais tempo a ultrapassar um pequeno amuo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais gosta de dar palpites sobre tudo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de começar uma discussão por causa de uma regra de jogo?", "pista": "É o nome de um jogador"},
    # --- PARTE 1: NOME DE UM JOGADOR — NOVAS (1 a 100) ---
    # Férias, viagens e passeios (1-10)
    {"pergunta": "Quem é o mais provável de se esquecer da escova de dentes numa viagem?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem reclama mais do calor ou das caminhadas durante as férias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem quer acordar às 7h da manhã mesmo estando de férias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a ficar com fome dez minutos depois de sair do hotel?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem compra mais lembranças ou ímanes de frigorífico sem necessidade?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de levar um casaco de inverno para um dia de 25 graus?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais discute se deve ir pela autoestrada ou pela nacional?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fica mais tempo a tirar fotos à paisagem antes de seguir caminho?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de adormecer no avião antes mesmo de descolar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais verifica se fechou a porta de casa três vezes seguidas?", "pista": "É o nome de um jogador"},

    # Mesa, comida e restaurantes (11-20)
    {"pergunta": "Quem pede sempre 'só uma garfada' do prato dos outros e come metade?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem faz mais barulho a comer batatas fritas ou pipocas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem come mais devagar e deixa toda a gente à espera no fim da refeição?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de pôr demasiado sal antes sequer de provar a comida?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais se queixa de restaurantes com porções pequenas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem nunca sabe o que quer jantar mas rejeita todas as sugestões?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a abrir o frigorífico cinco minutos depois de já ter comido?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem come coisas estranhas às três da manhã como se fosse um banquete?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de mandar vir comida por app mesmo tendo o frigorífico cheio?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem avalia os restaurantes quase só pelo pão e pela sobremesa?", "pista": "É o nome de um jogador"},

    # Conversas, humor e social (21-30)
    {"pergunta": "Quem conta uma história de dois minutos e demora quinze a lá chegar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem interrompe mais vezes os outros a meio de uma frase?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem ri-se da própria piada antes de a acabar de contar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de dizer 'não te posso contar, é segredo' e contar tudo logo a seguir?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ficar amigo do empregado de mesa em dois minutos?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais despistado sobre as datas de aniversário da própria família?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem inventa palavras novas quando não se lembra da palavra certa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fala mais alto ao telemóvel mesmo quando está ao lado de outra pessoa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de começar a discutir um tema que não domina nada?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o rei ou a rainha de mudar de tema assim que se sente apertado?", "pista": "É o nome de um jogador"},

    # Tecnologia e compras online (31-40)
    {"pergunta": "Quem tem mais e-mails por ler no telemóvel?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de clicar em 'Esqueci-me da palavra-passe' sempre que entra numa conta?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem compra mais coisas baratas online e depois nem se lembra do que encomendou?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem deixa mais encomendas na porta sem abrir durante dias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de carregar o telemóvel com um cabo todo remendado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem usa o mesmo fundo de ecrã há mais de cinco anos?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais reclama que a internet está lenta mesmo quando está ótima?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem envia mais memes ou vídeos nos grupos fora de horas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo a escolher uma série na Netflix do que a vê-la?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem vê os mesmos filmes ou séries repetidos em vez de começar algo novo?", "pista": "É o nome de um jogador"},

    # Manias caseiras e quotidiano (41-50)
    {"pergunta": "Quem acumula mais copos ou garrafas de água na mesa de cabeceira?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem deixa sempre as luzes acesas nas divisões vazias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem anda sempre a fechar as janelas ou a queixar-se de correntes de ar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ter uma gaveta só com 'trralha que pode fazer falta'?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem guarda mais sacos de plástico dentro de outro saco de plástico?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem dobra a roupa pior (ou manda tudo para cima da cadeira)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais a sair da cama mesmo depois de já estar acordado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fala mais sozinho enquanto faz tarefas domésticas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer da chávena de café até ficar gelada?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ligar o aquecedor ou o ar condicionado no máximo?", "pista": "É o nome de um jogador"},

    # Personalidade, estilo e hábitos (51-60)
    {"pergunta": "Quem usa sempre o mesmo estilo de roupa e recusa mudar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de comprar uma peça de roupa e só a usar uma vez?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem perde mais óculos de sol, guarda-chuvas ou carregadores?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais sensível ao frio?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais sensível ao calor?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se distrair com uma borboleta a meio de uma conversa séria?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fica mais tempo em frente ao espelho antes de sair?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de não saber onde pôs os óculos ou o telemóvel estando na mão?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais otimista mesmo quando tudo parece estar a correr mal?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem faz mais tempestade num copo de água por um pequeno imprevisto?", "pista": "É o nome de um jogador"},

    # Desporto, lazer e competição (61-70)
    {"pergunta": "Quem é o que mais reclama do árbitro a ver um jogo na TV?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem acha que treinava qualquer equipa melhor do que o treinador real?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se cansa mais depressa numa simples partida de futebol ou pingue-pongue?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de lesionar-se a fazer algo completamente banal?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo a escolher a música perfeita para treinar ou limpar a casa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem inventa as melhores desculpas para faltar a um treino ou caminhada?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de dizer 'só mais uma ronda' às duas da manhã?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem pede mais vezes para explicar as regras de novo a meio do jogo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fica mais desconfiado de toda a gente quando se joga ao impostor?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se defende pior quando é acusado nesta sala?", "pista": "É o nome de um jogador"},

    # Pequenas mentiras e contradições (71-80)
    {"pergunta": "Quem diz 'não tenho fome nenhuma' e depois come mais do que todos?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'eu não sou competitivo' e fica logo sério num jogo de cartas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'já estou a despachar-me' estando ainda de toalha na cabeça?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'vou deitar-me cedo hoje' e está online às duas da manhã?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'eu vou só olhar' na loja e sai com três sacos?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'não quero saber disso' mas continua a fazer perguntas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'confia em mim' logo antes de alguma coisa correr mal?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'eu leio isso depois' e nunca mais abre o link?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'daqui a cinco minutos desligo' e fica mais uma hora?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz 'eu nem gosto de doces' mas não resiste a um pastel de nata?", "pista": "É o nome de um jogador"},

    # Talentos, exageros e cenas engraçadas (81-90)
    {"pergunta": "Quem canta mais alto no chuveiro mesmo achando que ninguém ouve?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem faz as piores imitações mas tenta na mesma?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem a gargalhada mais contagiante (ou mais fácil de reconhecer ao longe)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem seria o melhor comentador de um reality show?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem seria o primeiro a aceitar ir a um concurso de televisão?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se dava pior num restaurante cheio se tivesse de trabalhar à mesa uma noite?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se enganar a responder a 'Bom apetite' com 'Igualmente'?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de acenar de volta a alguém que não estava a acenar para si?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de dizer 'adeus' ao telefone e depois descobrir que a outra pessoa não desligou?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de ir ao supermercado comprar só pão e voltar sem pão?", "pista": "É o nome de um jogador"},

    # Dinheiro, sorte e organização (91-100)
    {"pergunta": "Quem é o mais provável de achar uma nota de 20 euros num casaco de inverno?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem menos sorte em sorteios, rifas ou jogos de dados?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer de cancelar um período experimental grátis?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem guarda mais talões e faturas na carteira sem motivo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de deixar uma prenda para comprar no próprio dia à pressa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem embrulha pior os presentes de Natal?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a ficar ansioso se o saldo da conta baixar um pouco?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de negociar até o preço do café se fosse possível?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o melhor a organizar um jantar de grupo sem stress?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de chegar com meia hora de antecedência e ficar à espera no carro?", "pista": "É o nome de um jogador"},

    # --- PARTE 2: OPINIÕES, DEBATES E POLÉMICA LEVE — NOVAS (101 a 200) ---
    # Comida, cozinha e pequenos vícios (101-115)
    {"pergunta": "Cereal primeiro ou leite primeiro?", "pista": "É uma escolha"},
    {"pergunta": "Bifana ou prego no pão?", "pista": "É uma escolha"},
    {"pergunta": "Arroz solto ou arroz malandrinho?", "pista": "É uma escolha"},
    {"pergunta": "Batatas fritas caseiras ou congeladas: nota-se mesmo assim tanto a diferença?", "pista": "É uma opinião curta"},
    {"pergunta": "Pão com manteiga e queijo ou pão com fiambre e queijo?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o legume que quase toda a gente finge que tolera?", "pista": "É um legume"},
    {"pergunta": "Pizza de massa fina ou massa alta?", "pista": "É uma escolha"},
    {"pergunta": "Água com gás: refrescante ou sabe a estática de televisão?", "pista": "É uma opinião curta"},
    {"pergunta": "Chouriço assado ou alheira?", "pista": "É uma escolha"},
    {"pergunta": "Comer restos do dia anterior ao pequeno-almoço: genial ou estranho?", "pista": "É uma opinião curta"},
    {"pergunta": "Misturar doce com salgado (como melão com presunto): sim ou nunca?", "pista": "É uma opinião curta"},
    {"pergunta": "Beber café descafeinado faz algum sentido?", "pista": "É uma opinião curta"},
    {"pergunta": "Chocolate branco: conta como chocolate de verdade ou não?", "pista": "É uma opinião curta"},
    {"pergunta": "Comer fruta com faca e garfo: chique ou exagero?", "pista": "É uma opinião curta"},
    {"pergunta": "Maionese nas batatas fritas: melhor que ketchup ou pior?", "pista": "É uma opinião curta"},

    # Etiqueta, ruas e convívio (116-130)
    {"pergunta": "Pessoas que andam devagar lado a lado no passeio: merecem buzina?", "pista": "É uma opinião curta"},
    {"pergunta": "Não devolver o carrinho do supermercado ao sítio: preguiça imperdoável ou sem importância?", "pista": "É uma opinião curta"},
    {"pergunta": "Reclinar o banco ao máximo no avião ou autocarro: direito ou falta de civismo?", "pista": "É uma opinião curta"},
    {"pergunta": "Chegar a uma festa sem avisar que trazes mais alguém: aceitável ou nunca?", "pista": "É uma opinião curta"},
    {"pergunta": "Abrir os presentes à frente de quem os deu ou só depois em casa?", "pista": "É uma escolha"},
    {"pergunta": "Cumprimentar desconhecidos no elevador ou ficar em silêncio a olhar para o telemóvel?", "pista": "É uma escolha"},
    {"pergunta": "Responder 'tudo bem' por educação mesmo quando o dia está a ser péssimo?", "pista": "É uma opinião curta"},
    {"pergunta": "Pedir ao empregado para tirar uma foto de grupo mais de uma vez: aceitável?", "pista": "É uma opinião curta"},
    {"pergunta": "Deixar uma gorjeta simbólica de cêntimos é pior do que não deixar nada?", "pista": "É uma opinião curta"},
    {"pergunta": "Dizer 'saúde' quando alguém espirra três vezes seguidas: diz-se sempre ou só na primeira?", "pista": "É uma opinião curta"},
    {"pergunta": "Usar óculos de sol dentro de centros comerciais: estilo ou exagero?", "pista": "É uma opinião curta"},
    {"pergunta": "Deixar o telemóvel em cima da mesa virado para baixo: suspeito ou normal?", "pista": "É uma opinião curta"},
    {"pergunta": "Mandar mensagem a perguntar 'estás disponível?' antes de ligar: obrigatório hoje em dia?", "pista": "É uma opinião curta"},
    {"pergunta": "Furar a fila só para 'fazer uma pergunta rápida': vale ou irrita?", "pista": "É uma opinião curta"},
    {"pergunta": "Sentar-se à mesa perto da cozinha ou longe perto da janela num restaurante?", "pista": "É uma escolha"},

    # Casa, rotina e vida adulta (131-145)
    {"pergunta": "Roupa dobrada perfeitamente ou arrumada por 'zonas' dentro do armário?", "pista": "É uma escolha"},
    {"pergunta": "Papel higiénico virado para fora ou para dentro?", "pista": "É uma escolha"},
    {"pergunta": "Janela aberta para dormir mesmo no inverno: saudável ou loucura?", "pista": "É uma opinião curta"},
    {"pergunta": "Toalha de banho: usa-se quantos dias antes de ir para lavar?", "pista": "É um número de dias"},
    {"pergunta": "Deixar a porta do quarto aberta ou fechada ao dormir?", "pista": "É uma escolha"},
    {"pergunta": "Lavar o carro à mão ou levar à lavagem automática?", "pista": "É uma escolha"},
    {"pergunta": "Cozinhar todos os dias ou fazer marmitas para a semana toda?", "pista": "É uma escolha"},
    {"pergunta": "Ter muitas almofadas decorativas na cama: bonito ou perda de tempo?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é a pior divisão da casa para pintar ou fazer obras?", "pista": "É uma divisão"},
    {"pergunta": "Aspirar ou passar a esfregona: qual é mais chato?", "pista": "É uma escolha"},
    {"pergunta": "Supermercado online ou ir fisicamente às compras?", "pista": "É uma escolha"},
    {"pergunta": "Comer na cozinha ou na sala a ver televisão?", "pista": "É uma escolha"},
    {"pergunta": "Despertador com música suave ou som estridente de emergência?", "pista": "É uma escolha"},
    {"pergunta": "Dormir com meias no inverno: conforto ou crime?", "pista": "É uma opinião curta"},
    {"pergunta": "Fazer uma sesta de 20 minutos ou dormir uma hora inteira?", "pista": "É uma escolha"},

    # Viagens, carro e fins de semana (146-160)
    {"pergunta": "Viajar de carro com amigos ou de avião em menos tempo?", "pista": "É uma escolha"},
    {"pergunta": "Assento à janela ou assento ao corredor no avião?", "pista": "É uma escolha"},
    {"pergunta": "Chegar ao aeroporto três horas antes ou mesmo no limite?", "pista": "É uma escolha"},
    {"pergunta": "Férias de inverno na neve ou férias de verão na praia?", "pista": "É uma escolha"},
    {"pergunta": "Hotel com tudo incluído ou alojamento local para explorar?", "pista": "É uma escolha"},
    {"pergunta": "Levar só bagagem de mão ou despachar uma mala grande?", "pista": "É uma escolha"},
    {"pergunta": "GPS com voz ligada ou em silêncio a olhar para o ecrã?", "pista": "É uma escolha"},
    {"pergunta": "Ouvir rádio, playlist própria ou silêncio total na viagem?", "pista": "É uma escolha"},
    {"pergunta": "Carro manual ou carro automático?", "pista": "É uma escolha"},
    {"pergunta": "Domingos são para sair de casa ou para não vestir roupa de rua o dia todo?", "pista": "É uma escolha"},
    {"pergunta": "Sair à sexta à noite ou ao sábado à noite?", "pista": "É uma escolha"},
    {"pergunta": "Pôr o relógio 5 minutos adiantado ajuda a não chegar atrasado?", "pista": "É uma opinião curta"},
    {"pergunta": "Usar o modo de poupança de energia no telemóvel desde os 100% ou só no fim?", "pista": "É uma escolha"},
    {"pergunta": "Mapa em papel ou Google Maps até dentro do próprio bairro?", "pista": "É uma escolha"},
    {"pergunta": "Museus nas férias: imperdível ou prefiro ficar numa esplanada?", "pista": "É uma opinião curta"},

    # Tecnologia, redes e entretenimento (161-175)
    {"pergunta": "Notificações ligadas para tudo ou tudo silenciado o dia inteiro?", "pista": "É uma escolha"},
    {"pergunta": "Responder a mensagens logo ou esperar umas horas para não parecer colado?", "pista": "É uma escolha"},
    {"pergunta": "Grupos de WhatsApp grandes: divertidos ou uma fonte de stress?", "pista": "É uma opinião curta"},
    {"pergunta": "Ver vídeos em velocidade 1.5x ou 2x: produtividade ou impaciência exagerada?", "pista": "É uma opinião curta"},
    {"pergunta": "Usar modo escuro ou modo claro nas apps?", "pista": "É uma escolha"},
    {"pergunta": "Ver séries um episódio por semana ou tudo seguido numa maratona?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o género de filme mais previsível de todos?", "pista": "É um género de filme"},
    {"pergunta": "Filmes de terror: divertidos ou completamente dispensáveis?", "pista": "É uma opinião curta"},
    {"pergunta": "Falar durante o filme no cinema merece olhar mortal?", "pista": "É uma opinião curta"},
    {"pergunta": "Podcasts: ouves com atenção ou só como ruído de fundo?", "pista": "É uma escolha"},
    {"pergunta": "Ouvir música com letras tristes quando estás bem ou só quando estás em baixo?", "pista": "É uma escolha"},
    {"pergunta": "Jogos digitais ou jogos de tabuleiro físicos numa noite de amigos?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o tipo de anúncio online que mais te tira do sério?", "pista": "É um tipo de anúncio"},
    {"pergunta": "Fazer uma pausa total das redes sociais por um mês: fácil ou difícil?", "pista": "É uma opinião curta"},
    {"pergunta": "Guardar centenas de fotos na cloud sem nunca as organizar: normal ou caos?", "pista": "É uma opinião curta"},

    # Dinheiro, moda e escolhas pessoais (176-188)
    {"pergunta": "Comprar uma coisa cara que dure 10 anos ou barata e trocar mais vezes?", "pista": "É uma escolha"},
    {"pergunta": "Pagar por entrega rápida ou esperar uma semana para poupar uns euros?", "pista": "É uma escolha"},
    {"pergunta": "Dinheiro físico na carteira ou só cartão/MB Way?", "pista": "É uma escolha"},
    {"pergunta": "Preferes saber o preço das prendas que recebes ou preferes nunca saber?", "pista": "É uma escolha"},
    {"pergunta": "Roupa de segunda mão: ótima oportunidade ou não te convence?", "pista": "É uma opinião curta"},
    {"pergunta": "Sapatilhas brancas sempre impecáveis ou já gastas com uso?", "pista": "É uma escolha"},
    {"pergunta": "Chinelos com meias em casa: conforto absoluto ou erro grave?", "pista": "É uma opinião curta"},
    {"pergunta": "Perfume forte que se sente ao longe ou discreto?", "pista": "É uma escolha"},
    {"pergunta": "Cortar o cabelo sempre igual ou arriscar mudar de estilo?", "pista": "É uma escolha"},
    {"pergunta": "Gastar dinheiro em experiências ou em objetos materiais?", "pista": "É uma escolha"},
    {"pergunta": "Prenda embrulhada com todo o cuidado ou dentro de um saco de papel com laço?", "pista": "É uma escolha"},
    {"pergunta": "Guardar moedas para o mealheiro ou gastá-las logo no café?", "pista": "É uma escolha"},
    {"pergunta": "Black Friday: descontos a sério ou só marketing?", "pista": "É uma opinião curta"},

    # Dilemas rápidos e opiniões divertidas (189-200)
    {"pergunta": "Preferias nunca mais apanhar trânsito ou nunca mais esperar numa fila?", "pista": "É uma escolha"},
    {"pergunta": "Preferias poder pausar o tempo ou voltar cinco minutos atrás?", "pista": "É uma escolha"},
    {"pergunta": "Preferias ser muito bom a cozinhar ou muito bom a cantar?", "pista": "É uma escolha"},
    {"pergunta": "Preferias ter sempre mesa livre no restaurante ou lugar à porta para estacionar?", "pista": "É uma escolha"},
    {"pergunta": "Preferias nunca mais esquecer um nome ou nunca mais esquecer onde deixaste as chaves?", "pista": "É uma escolha"},
    {"pergunta": "Preferias viver num sítio onde é sempre primavera ou sempre outono?", "pista": "É uma escolha"},
    {"pergunta": "Preferias ter um chef pessoal ou alguém para limpar e arrumar a casa?", "pista": "É uma escolha"},
    {"pergunta": "Preferias ler pensamentos durante cinco minutos por dia ou ser invisível cinco minutos por dia?", "pista": "É uma escolha"},
    {"pergunta": "Preferias um filme excelente com um final fraco ou um filme razoável com um final épico?", "pista": "É uma escolha"},
    {"pergunta": "O que é mais satisfatório: riscar uma tarefa da lista ou deitar-se em lençóis lavados?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o talento mais útil que a escola devia ensinar a sério?", "pista": "É uma competência"},
    {"pergunta": "Qual é a pequena coisa do dia a dia que te dá uma alegria desproporcionada?", "pista": "É uma pequena coisa / ação"},
    # Relações, encontros e vida social (11-20)
    {"pergunta": "Quem é o mais esquisito para escolher um filme ou restaurante em grupo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a dizer 'não bebo muito hoje' e depois exagera?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de desaparecer de uma festa sem se despedir?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem inventa as desculpas menos credíveis para ficar em casa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais fofoqueiro (mas diz que não liga a cusquices)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de mandar uma mensagem e arrepender-se logo a seguir?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de deixar toda a gente em 'visto' durante dois dias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais ciumento com o próprio prato de comida?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a querer dar conselhos de amor?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de confundir o nome de alguém que já conhece há anos?", "pista": "É o nome de um jogador"},

    # Dinheiro e compras (21-30)
    {"pergunta": "Quem é o mais forreta quando chega a hora de dividir a conta?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais reclama dos preços mas continua a comprar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem gasta dinheiro em mais coisas que depois nunca usa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de comprar uma coisa só porque estava em promoção?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem demora mais tempo a fazer uma compra simples no supermercado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais pede descontos ou tenta regatear?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer da carteira exatamente no dia do jantar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem ficaria sem dinheiro mais rápido se ganhasse um prémio grande?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais obcecado em comparar preços em cinco sites diferentes?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de pagar uma prenda a meias e esquecer-se de transferir a sua parte?", "pista": "É o nome de um jogador"},

    # Jogos, competição e desporto (31-40)
    {"pergunta": "Quem é o pior a perder aqui na sala?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais chato quando ganha um jogo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem culpa sempre a sorte ou o baralho quando perde?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais capaz de fazer uma pequena batota só para se rir?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem fica mais nervoso quando é o impostor?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem disfarça melhor quando está a mentir num jogo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o primeiro a acusar toda a gente sem provas nenhumas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem muda de estratégia a meio do jogo e estraga tudo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de dizer 'eu já sabia!' depois de acabar a ronda?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem leva os jogos de família demasiado a sério?", "pista": "É o nome de um jogador"},

    # Carro, trânsito e atrasos (41-50)
    {"pergunta": "Quem diz 'estou a chegar' quando ainda nem saiu de casa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais impaciente no trânsito?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem manda mais bocas aos outros condutores dentro do carro?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o pior passageiro (sempre a travar com o pé no chão)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem escolhe as piores músicas para uma viagem de carro?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de estacionar mal e dizer 'está ótimo assim'?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem anda sempre com o depósito de combustível na reserva?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se perde com mais facilidade mesmo a olhar para o GPS?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de apanhar uma multa por distração?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais reclama do ar condicionado no carro?", "pista": "É o nome de um jogador"},

    # Casa, família e tarefas (51-60)
    {"pergunta": "Quem é o que mais foge na hora de arrumar a cozinha?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de deixar a loiça de molho durante três dias?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais crítico com a arrumação dos outros?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem controla melhor o comando da TV e nunca o larga?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de estragar uma roupa branca na máquina de lavar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer de estender a roupa lavada?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se acha o melhor cozinheiro do grupo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem dá mais palpite enquanto outra pessoa está a cozinhar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é claramente o favorito dos animais de estimação (ou das avós)?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de adormecer cinco minutos depois de começar o filme?", "pista": "É o nome de um jogador"},

    # Telemóvel e internet (61-70)
    {"pergunta": "Quem tem as opiniões mais polémicas nos grupos de WhatsApp?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem manda áudios demasiado compridos que ninguém ouve até ao fim?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais viciado em ver reels ou vídeos curtos com o som alto?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de mandar uma foto ou mensagem para o grupo errado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem o telemóvel mais cheio de prints e fotos repetidas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de acreditar numa notícia falsa sem verificar?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tira vinte fotos seguidas até gostar de uma?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem responde às mensagens mentalmente e depois esquece-se?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem está sempre com a bateria abaixo dos 15%?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de dar like numa foto antiga sem querer?", "pista": "É o nome de um jogador"},

    # Opiniões, humor e caos leve (71-80)
    {"pergunta": "Quem tem o sentido de humor mais duvidoso?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem conta as piadas mais secas do grupo?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se ri sempre no pior momento possível?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de mandar uma boca sem filtro num jantar sério?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem tem o gosto mais duvidoso para séries ou filmes?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem diz que não gosta de reality shows mas sabe tudo o que lá se passa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem defende opiniões impopulares só para chatear os outros?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem muda de assunto mais depressa quando está a perder um argumento?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem faz mais drama quando o restaurante não tem o que queria?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de reclamar do tempo faça sol ou faça chuva?", "pista": "É o nome de um jogador"},

    # Trabalho, escola e preguiça (81-90)
    {"pergunta": "Quem é o mais provável de fingir que está ocupado para não lhe pedirem favores?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem deixa sempre tudo para a última hora e depois reclama do stress?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais preguiçoso ao domingo de manhã?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem promete mais vezes começar uma dieta ou o ginásio na segunda-feira?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem se queixa mais de sono mesmo tendo dormido oito horas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se esquecer de um compromisso marcado há um mês?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais desorganizado com papéis, e-mails e horários?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o que mais usa a frase 'logo se vê'?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem ia ser o patrão mais exigente se abrisse um negócio?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de responder 'eu não sabia' mesmo tendo sido avisado?", "pista": "É o nome de um jogador"},

    # Situações hipotéticas divertidas (91-100)
    {"pergunta": "Quem era o primeiro a ser expulso se vivêssemos todos numa casa de reality show?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem duraria menos tempo sem telemóvel nem internet?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de se gabar se aparecesse 5 segundos na televisão?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de tropeçar num sítio completamente plano em público?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de fazer um filme na cabeça por causa de um barulho à noite?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem entrava em pânico mais depressa se o voo atrasasse três horas?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de contar um segredo sem querer enquanto conversa?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem seria o mais difícil de convencer a ir acampar sem eletricidade?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de falar mais alto quando está entusiasmado?", "pista": "É o nome de um jogador"},
    {"pergunta": "Quem é o mais provável de dizer 'já vou' e ficar mais meia hora no sofá?", "pista": "É o nome de um jogador"},

    # --- PARTE 2: OPINIÕES, DEBATES E POLÉMICA LEVE (101 a 200) ---
    # Comida e costumes portugueses (101-115)
    {"pergunta": "Qual é o prato tradicional português que achas mais sobrevalorizado?", "pista": "É uma comida portuguesa"},
    {"pergunta": "Ananás na pizza: aceitável ou um crime?", "pista": "É uma opinião curta"},
    {"pergunta": "Francesinha: com ou sem ovo? (Ou é melhor nem levar molho a mais?)", "pista": "É uma opinião curta"},
    {"pergunta": "Pastel de nata: simples ou com canela?", "pista": "É uma escolha"},
    {"pergunta": "Qual é a pior comida de festa ou de Natal em Portugal?", "pista": "É uma comida"},
    {"pergunta": "É aceitável pôr ketchup em massa ou arroz?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é o alimento que toda a gente gosta mas tu não consegues perceber porquê?", "pista": "É uma comida"},
    {"pergunta": "Comer no cinema: pipocas doces ou salgadas?", "pista": "É uma escolha"},
    {"pergunta": "Azeitonas na mesa: devia ser sempre grátis ou pagas à parte?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é a sobremesa que mais gente finge que adora?", "pista": "É uma sobremesa"},
    {"pergunta": "Café: cheio, normal ou curto?", "pista": "É uma escolha"},
    {"pergunta": "Super Bock ou Sagres?", "pista": "É uma marca de cerveja"},
    {"pergunta": "Bacalhau: qual é a única forma que não te convence?", "pista": "É um prato de bacalhau"},
    {"pergunta": "Sopa antes do prato principal: obrigatória ou dispensável?", "pista": "É uma opinião curta"},
    {"pergunta": "Sandes com pão do dia anterior ou fruta madura demais: o que é pior?", "pista": "É uma escolha"},

    # Dia a dia e etiqueta moderna (116-130)
    {"pergunta": "Mandar áudios de mais de 2 minutos é aceitável ou falta de respeito?", "pista": "É uma opinião curta"},
    {"pergunta": "Deixar uma mensagem em 'visto' durante um dia inteiro é normal?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é a regra de etiqueta que mais pessoas ignoram hoje em dia?", "pista": "É um comportamento"},
    {"pergunta": "Falar em alta voz ao telemóvel em locais públicos devia dar multa?", "pista": "É uma opinião curta"},
    {"pergunta": "Descalçar os sapatos ao entrar em casa de alguém: obrigatório ou estranho?", "pista": "É uma opinião curta"},
    {"pergunta": "Levar telemóvel para a mesa num jantar de família devia ser proibido?", "pista": "É uma opinião curta"},
    {"pergunta": "Dividir a conta igualmente ou cada um paga exatamente o que consumiu?", "pista": "É uma escolha / opinião"},
    {"pergunta": "Qual é o atraso máximo aceitável antes de se tornar falta de educação?", "pista": "É um número de minutos"},
    {"pergunta": "Deixar o prato sujo no lava-loiça para o 'dia seguinte': aceitável ou preguiça?", "pista": "É uma opinião curta"},
    {"pergunta": "Emprestar livros ou dinheiro: qual dos dois nunca mais volta?", "pista": "É uma escolha"},
    {"pergunta": "Usar pijama para ir só à padaria ou ao lixo: sim ou não?", "pista": "É uma opinião curta"},
    {"pergunta": "Dar gorjeta em Portugal: só em serviço excelente ou sempre?", "pista": "É uma opinião curta"},
    {"pergunta": "Ouvir música sem auscultadores na praia é aceitável?", "pista": "É uma opinião curta"},
    {"pergunta": "Bater palmas quando o avião aterra: simpático ou vergonha alheia?", "pista": "É uma opinião curta"},
    {"pergunta": "Desligar o alarme e dormir mais 5 minutos ('snooze'): ajuda ou piora?", "pista": "É uma opinião curta"},

    # Dinheiro, consumo e trabalho (131-145)
    {"pergunta": "A partir de que preço um jantar normal já é um exagero?", "pista": "É um valor em euros"},
    {"pergunta": "Teletrabalho ou presencial: qual é realmente melhor?", "pista": "É uma escolha"},
    {"pergunta": "Qual é a profissão que parece mais fácil de fora do que realmente é?", "pista": "É uma profissão"},
    {"pergunta": "Qual é a compra mais estúpida que quase toda a gente já fez pelo menos uma vez?", "pista": "É um objeto / compra"},
    {"pergunta": "Comprar roupa cara de marca: qualidade ou só marketing?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é o maior desperdício de dinheiro mensal da maioria das pessoas?", "pista": "É uma despesa"},
    {"pergunta": "É melhor poupar para viajar ou gastar em coisas para o dia a dia?", "pista": "É uma escolha"},
    {"pergunta": "Férias em Portugal ou no estrangeiro pelo mesmo preço?", "pista": "É uma escolha"},
    {"pergunta": "Um carro novo mais simples ou um usado melhor pelo mesmo valor?", "pista": "É uma escolha"},
    {"pergunta": "O que é pior num emprego: salário mais baixo ou mau ambiente?", "pista": "É uma escolha"},
    {"pergunta": "Reuniões que podiam ser um e-mail: acontecem demais?", "pista": "É uma opinião curta"},
    {"pergunta": "Pagar por água engarrafada cara em restaurantes: vale a pena?", "pista": "É uma opinião curta"},
    {"pergunta": "Subscrições de streaming: quantas são o limite antes de virar exagero?", "pista": "É um número"},
    {"pergunta": "Qual é o mês em que o dinheiro parece desaparecer mais depressa?", "pista": "É um mês do ano"},
    {"pergunta": "Trabalhar quatro dias por semana mais horas ou cinco dias normais?", "pista": "É uma escolha"},

    # Relações e amizades (146-158)
    {"pergunta": "Quem deve dar o primeiro passo depois de um primeiro encontro?", "pista": "É uma opção curta"},
    {"pergunta": "Qual é a pior coisa que alguém pode fazer num grupo de amigos?", "pista": "É uma atitude"},
    {"pergunta": "Ser demasiado sincero é sempre uma qualidade ou às vezes é falta de tacto?", "pista": "É uma opinião curta"},
    {"pergunta": "Ficar amigo de um ex: saudável ou má ideia?", "pista": "É uma opinião curta"},
    {"pergunta": "Num jantar de casal, mexer no telemóvel é falta de atenção?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é o tema de conversa que devia ser evitado no primeiro encontro?", "pista": "É um tema"},
    {"pergunta": "Uma mentira pequena para evitar uma discussão inútil: sim ou não?", "pista": "É uma opinião curta"},
    {"pergunta": "É pior um amigo que se atrasa sempre ou um amigo que cancela em cima da hora?", "pista": "É uma escolha"},
    {"pergunta": "Dar prendas práticas ou prendas surpresa (mesmo menos úteis)?", "pista": "É uma escolha"},
    {"pergunta": "Festa de aniversário grande com toda a gente ou jantar pequeno só com os mais próximos?", "pista": "É uma escolha"},
    {"pergunta": "Convidar toda a gente para o casamento ou cortar a lista ao mínimo?", "pista": "É uma escolha"},
    {"pergunta": "Atenção e mensagens o dia todo numa relação: romântico ou sufocante?", "pista": "É uma opinião curta"},
    {"pergunta": "Morar perto dos pais ou o mais longe possível para ter independência?", "pista": "É uma escolha"},

    # Cultura pop, TV, desporto e redes (159-172)
    {"pergunta": "Qual é o filme super famoso que toda a gente adora mas tu achaste mediano?", "pista": "É um filme"},
    {"pergunta": "Série que começou incrível mas estragou-se completamente no fim?", "pista": "É uma série"},
    {"pergunta": "Ver filmes dobrados ou sempre legendados?", "pista": "É uma escolha"},
    {"pergunta": "Qual é a rede social mais irritante hoje em dia?", "pista": "É uma rede social"},
    {"pergunta": "O que é mais irritante no Instagram: fotos demasiado editadas ou frases motivacionais?", "pista": "É uma escolha"},
    {"pergunta": "Músicas de Natal: começar em novembro ou só em dezembro?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o desporto que tem os comentadores mais irritantes?", "pista": "É um desporto"},
    {"pergunta": "O VAR melhorou o futebol ou tirou-lhe a emoção?", "pista": "É uma opinião curta"},
    {"pergunta": "Qual é o programa de TV que toda a gente critica mas continua a ter audiências?", "pista": "É um programa de TV"},
    {"pergunta": "Concertos: ver tudo ao vivo ou gravar vídeos no telemóvel?", "pista": "É uma escolha"},
    {"pergunta": "Ler o livro primeiro ou ver logo o filme?", "pista": "É uma escolha"},
    {"pergunta": "Música atual ou clássicos de há 20 anos?", "pista": "É uma escolha"},
    {"pergunta": "Bandas ou cantores que fazem sempre exatamente a mesma música?", "pista": "É um artista / banda"},
    {"pergunta": "Spoilers de uma série antiga: após quanto tempo deixa de ser culpa de quem conta?", "pista": "É um tempo / prazo"},

    # Hábitos, estações e lugares (173-186)
    {"pergunta": "Verão com 40 graus ou inverno a chover sem parar: qual é pior?", "pista": "É uma estação / escolha"},
    {"pergunta": "Praia de areia ou piscina sem areia?", "pista": "É uma escolha"},
    {"pergunta": "Dormir com frio e muitos cobertores ou com calor sem nada?", "pista": "É uma escolha"},
    {"pergunta": "Acordar cedo e aproveitar o dia ou ficar acordado até tarde?", "pista": "É uma escolha"},
    {"pergunta": "Mudar a hora duas vezes por ano: faz sentido ou devia acabar?", "pista": "É uma opinião curta"},
    {"pergunta": "Cidade grande cheia de movimento ou vila tranquila no interior?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o sítio em Portugal onde o trânsito é mais desesperante?", "pista": "É uma cidade / zona"},
    {"pergunta": "Viajar tudo planeado ao minuto ou improvisar na hora?", "pista": "É uma escolha"},
    {"pergunta": "Férias para descansar sem fazer nada ou para andar o dia todo a visitar coisas?", "pista": "É uma escolha"},
    {"pergunta": "Tomar banho de manhã ou à noite antes de dormir?", "pista": "É uma escolha"},
    {"pergunta": "Qual é o pior dia da semana e porquê (sem dizer segunda)?", "pista": "É um dia da semana"},
    {"pergunta": "Cão ou gato: qual dá menos trabalho e mais alegria?", "pista": "É um animal"},
    {"pergunta": "Fazer a cama todos os dias de manhã: essencial ou perda de tempo?", "pista": "É uma opinião curta"},
    {"pergunta": "Ir ao ginásio cedo antes do trabalho ou ao fim da tarde?", "pista": "É uma escolha"},

    # Dilemas rápidos para debate (187-200)
    {"pergunta": "Preferias nunca mais poder comer doces ou nunca mais comer fritos?", "pista": "É uma escolha"},
    {"pergunta": "Preferias saber exatamente o que as pessoas pensam de ti ou nunca saber?", "pista": "É uma escolha"},
    {"pergunta": "Preferias viver sem ar condicionado no verão ou sem aquecimento no inverno?", "pista": "É uma escolha"},
    {"pergunta": "Preferias nunca mais poder ouvir música ou nunca mais poder ver filmes/séries?", "pista": "É uma escolha"},
    {"pergunta": "Preferias ganhar menos e ter férias o dobro do tempo, ou ganhar mais e ter metade das férias?", "pista": "É uma escolha"},
    {"pergunta": "Preferias viajar sempre de avião grátis ou ter carro e combustível grátis para sempre?", "pista": "É uma escolha"},
    {"pergunta": "Preferias falar todas as línguas do mundo ou saber tocar todos os instrumentos?", "pista": "É uma escolha"},
    {"pergunta": "Preferias voltar 10 anos atrás com o que sabes hoje ou avançar 10 anos para ver como estás?", "pista": "É uma escolha"},
    {"pergunta": "Preferias ter sempre bateria infinita no telemóvel ou Wi-Fi perfeito em qualquer lugar?", "pista": "É uma escolha"},
    {"pergunta": "Qual é a opinião mais impopular mas inofensiva que defendes?", "pista": "É uma opinião pessoal"},
    {"pergunta": "Qual é a coisa que os adultos fazem que não faz sentido nenhum?", "pista": "É um hábito / comportamento"},
    {"pergunta": "Qual é a coisa mais sobrevalorizada das redes sociais?", "pista": "É uma tendência / hábito"},
    {"pergunta": "Uma regra de trânsito que achas que devia ser mais rigorosa?", "pista": "É uma regra de trânsito"},
    {"pergunta": "Qual é o hábito mais irritante de quem vai sentado ao teu lado no avião ou autocarro?", "pista": "É um comportamento"},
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
