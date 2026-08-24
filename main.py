from math import log2

acertos = 0
falhas = 0
substituicao = 0

# classe para a linha da cache
class Linha_cache:
    def __init__(self, linha_cache, prioridade, tag):
        self.prioridade = 0
        self.linha_cache = {}
        self.tag = tag


# muda de decimal pra binário
def decimal_para_binario(teste):
    return bin(teste).replace("0b", "")


# Lê um arquivo com a memória principal e a cache
def ler_arquivo_de_entrada(arq_entrada):
    entrada = {}
    cont = 0
    with open(arq_entrada, 'r') as file:
        for line in file:
            line = line.strip()
            entrada[cont] = line
            cont = cont + 1
    return entrada

#Lê as informações do arquivo sobre a cache e a memória principal
#Considera a cache vazia e a memória principal cheia
def ler_dados_do_arquivo(arq_data):
    memoria_principal = {}
    cache = {}
    cont_mp = 0
    cont_cache = 0
    with open(arq_data, 'r') as file:
        lendo_mp = False
        lendo_cache = False

        for line in file:
            line = line.strip()
            if line == 'MP = {':
                lendo_mp = True
                lendo_cache = False
                continue
            elif line == 'cache = {':
                lendo_cache = True
                lendo_mp = False
                continue
            elif line == '}':
                lendo_cache = False
                lendo_mp = False
                continue
            if lendo_cache and line:
                cache[cont_cache] = Linha_cache(line, '0', '0')
                cont_cache += 1

            elif lendo_mp and line:
                memoria_principal[cont_mp] = line
                cont_mp += 1

    return cont_mp, cont_cache, memoria_principal, cache

# verifica a quantidade de linhas por bloco da memória principal
def verificacao_bloco1_mp(arq_data):
    conta_a_linha = 0
    mp = False
    with open(arq_data, 'r') as file:
        for line in file:
            line = line.strip()
            if line == 'MP = {':
                mp = True
            elif line == '}':
                mp = False
            elif mp:
                if line.strip() == '':
                    break
                conta_a_linha += 1
    return conta_a_linha


# verifica a quantidade de linhas por conjunto da cache
def verificacao_bloco1_cache(arq_data):
    conta_a_linha = 0
    cache = False
    with open(arq_data, 'r') as file:
        for line in file:
            line = line.strip()
            if line == 'cache = {':
                cache = True
            elif line == '}':
                cache = False
            elif cache:
                if line.strip() == '':
                    break
                conta_a_linha += 1
    return conta_a_linha


# transforma os índices em índices inteiros em indices binários
def enderecamento(endereco, bits):
    data_binario = {}
    for teste in endereco:
        chave_binaria = decimal_para_binario(teste)
        bits_atual = int(len(chave_binaria))
        if bits_atual < bits:
            chave_binaria = chave_binaria.zfill(bits)
        data_binario[chave_binaria] = endereco[teste]

    return data_binario


# Calcula a tag, s, d e w de acordo com a entrada do arquivo
def calculos(bits_mp, tamanho_cache, tamanho_mp, tamanho_bloco1_mp, tamanho_bloco1_cache):
    blocos_mp = int(log2(tamanho_mp // tamanho_bloco1_mp))  # s
    conjuntos_cache = int(log2(tamanho_cache // tamanho_bloco1_cache))  # d
    tag = blocos_mp - conjuntos_cache  # tag
    word = bits_mp - blocos_mp  # w
    return blocos_mp, conjuntos_cache, tag, word


# Acha o endereço e joga para uma lista com todos os endereços do bloco da memória principal
def bloco_mp_linha_cache(endereco_usuario, mp, s):
    lista = {}
    for indice, valor in mp.items():
        if endereco_usuario[:s] == indice[:s]:
            lista[indice] = valor
    return lista

# Joga um valor da memória principal, na cache se o conjunto estiver vazio
# Caso esteja cheia, ela chama a função com o algoritmo de substituição
def joga_na_cache(cache, endereco, memoria_principal, blocos_mp, conjuntos_cache, tag, n_linhas_cache, bits_cache):
    global falhas
    final = int(log2(n_linhas_cache))
    for chave in cache: #percorre a cache
        if endereco[tag:blocos_mp] == chave[:conjuntos_cache]: #compara qual conjunto da cache está o endereço
            if not cache[chave].linha_cache:
                cache[chave].linha_cache = bloco_mp_linha_cache(endereco, memoria_principal, blocos_mp)
                cache[chave].tag = endereco[:tag]
                falhas = falhas + 1
                return procurar_no_bloco(cache, chave, endereco)
            else:
                if chave[(bits_cache - final):] == (final * '1'):
                    falhas = falhas + 1
                    return lfu(chave, cache, bits_cache, final, endereco, blocos_mp, memoria_principal, tag)

#Algoritmo de substituição
def lfu(teste, cache, bits_cache, final, endereco_usuario, s, mp, tag):
    global substituicao
    substituicao = substituicao + 1
    prioridade = float('inf')
    chave_menos_usada = None
    for chave in cache:
        if chave[:(bits_cache - final)] == teste[:(bits_cache - final)]:
            if cache[chave].prioridade < prioridade:
                prioridade = cache[chave].prioridade
                chave_menos_usada = chave
    if chave_menos_usada is not None:
        cache[chave_menos_usada].linha_cache = bloco_mp_linha_cache(endereco_usuario, mp, s)
        cache[chave_menos_usada].tag = endereco_usuario[:tag]
        cache[chave_menos_usada].prioridade = 0
        print("Na linha {} houve substituição.".format(chave_menos_usada))
        return procurar_no_bloco(cache, chave_menos_usada, endereco_usuario)

#Mostra a cache quando é chamada
def printa_cache(cache):
    for chave in cache:
        print(cache[chave].linha_cache)

def print_mp(mp):
    for chave, valores in mp.items():
        print(chave, ":", valores)

#Verifica se a entrada é válida, ou seja, os a qauntidade de bits certa e se são só 0's e 1's
def verificacao_entrada(tamanho, endereco):
    if len(endereco) == tamanho and all(char in '01' for char in endereco):
        return 0
    return 1

#Procura se o endereço de entrada do usuário está na cache, se entá ele manda pra main
#Caso não esteja, ele chama uma função para acessar a memória principal e jogar na cache
def procurar_na_cache(memoria_principal, endereco, cache, s, d, tag, n_linhas_cache, bits_cache):
    global acertos
    for chave in cache:
        if endereco[tag:s] == chave[:d] and endereco[:tag] == cache[chave].tag:
            for tentativa in cache[chave].linha_cache:
                if tentativa == endereco:
                    cache[chave].prioridade = cache[chave].prioridade + 1
                    acertos = acertos + 1
                    return cache[chave].linha_cache[tentativa]
    return joga_na_cache(cache, endereco, memoria_principal, s, d, tag, n_linhas_cache, bits_cache)

#Procura o dado dentro do bloco que está dentro do conjunto da cache
def procurar_no_bloco(cache, chave, endereco):
    for tentativa in cache[chave].linha_cache:
        if tentativa == endereco:
            return cache[chave].linha_cache[tentativa]

#Mostra uma linha antes e a linha depois do dado acessado
def printa_linhas_antes_depois(cache, tag, s, d, endereco):
    lista = []
    teste = False
    guarda_antes = None
    guarda_valor_procurado = None
    for chave in cache:
        if teste:
            lista = guarda_antes, guarda_valor_procurado, cache[chave].linha_cache
            return lista
        if endereco[tag:s] == chave[:d]:
            if endereco[:tag] == cache[chave].tag:
                teste = True
                guarda_valor_procurado = cache[chave].linha_cache
            else:
                guarda_antes = cache[chave].linha_cache
