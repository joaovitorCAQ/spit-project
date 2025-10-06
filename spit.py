from queue import Queue
from dataclasses import dataclass
from typing import Optional
import mysql.connector
import ctypes
@dataclass # class arvore para rotacao de arvore 
class arv:
    informacao:int = 0
    esquerda:Optional["arv"] = None
    direita:Optional["arv"] = None
    altura:int = 1

@dataclass # class para lista encadeada
class linkd_list:
    informacao2:Optional["arv"] = None
    proximoNo:Optional["linkd_list"] = None

# chamndo o banco de dados 
conexao = mysql.connector.connect(
    host = "localhost",
    user = "kali_user",
    password = "99577425",
    database ="nitro"
)
# cursor = conexao.cursor()
# cursor.execute("SELECT cpf FROM meu_banco ORDER BY cpf")
# dados = cursor.fetchall()
# dados = [linha[0] for linha in dados]
try:
    lib = ctypes.CDLL('./extern_c.so')
except:
    lib = None

def validar_com_cpp():
    if not lib:
        print("Biblioteca C++ não disponível!")
        return
    
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf, nome, ID FROM cpf_invalido")
    
    for cpf, nome, id_val in cursor.fetchall():
        cpf_limpo = ''.join(filter(str.isdigit, cpf))
        if len(cpf_limpo) != 11:
            continue 
    
        cpf_array = (ctypes.c_int * 11)()
        for i in range(9):
            cpf_array[i] = int(cpf_limpo[i])
        
        dv1 = ctypes.c_int()
        dv2 = ctypes.c_int()
        lib.calculo(cpf_array, ctypes.byref(dv1), ctypes.byref(dv2))
        cpf_validado = cpf_limpo[:9] + str(dv1.value) + str(dv2.value)
        
        print(f": {cpf} -> {cpf_validado} - {nome}")
        
        cursor.execute("INSERT INTO meu_banco (nome, cpf) VALUES (%s, %s)", (nome, cpf_validado))
        cursor.execute("DELETE FROM cpf_invalido WHERE ID = %s", (id_val,))
    
    conexao.commit()


# funcao do menu interativo
def menu():
    print("===== MENU =====")
    print("[1] mostrar cpf ")
    print("[2] inserir cpf ")
    print("[3] cpfs invalidos ")
    print("[4] buscar cpf ")
    print("[5] Validar cpf ")
    print("[6] SAIR ")
    print("================")
    try:
        digitar = int(input("Escolha [1/6]: ").strip()) 
    except ValueError:
        print(" Digite apenas números de 1 a 6!")
        return menu() 
    return digitar

# funcao mostrar cpf ....
def mostrar():
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf, nome FROM meu_banco ORDER BY nome") 
    dados = cursor.fetchall()

    if not dados:
        print("Nenhum registro encontrado.")
    else:
        for linha in dados:
            print(f"CPF: {linha[0]}  Nome: {linha[1]}")
 
# funcao inserir .... 
def inserir_cpf(nome,cpf,data):
   
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf FROM meu_banco WHERE cpf = '%s'" % cpf)
    verificar = cursor.fetchall()

    if verificar:
        print(" cpf ja existe na base de dados ")
    else:
        sql = "INSERT INTO meu_banco (nome, cpf, data_cpf) VALUES (%s, %s, %s)"
        cursor.execute(sql, (nome, cpf, data))
        conexao.commit()
        print("registrado com sucesso!")

# funcao cpf invalido ....
def inserir_invalido():
    nome = input("Digite o nome: ").strip()
    cpf = input("Digite o CPF: ").strip()
    data = input("Digite a data (AAAA-MM-DD): ").strip()
    
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf FROM meu_banco WHERE cpf = %s", (cpf,))
    if cursor.fetchone():
        print("CPF já existe na tabela principal!")
        return
        
    cursor.execute("SELECT cpf FROM cpf_invalido WHERE cpf = %s", (cpf,))
    if cursor.fetchone():
        print("CPF já existe na tabela de inválidos!")
        return
    sql = "INSERT INTO cpf_invalido (nome, cpf, data_cpf) VALUES (%s, %s, %s)"
    cursor.execute(sql, (nome, cpf, data))
    conexao.commit()
    print("Inserido na tabela de CPF inválido!")
    
    resposta = input("Deseja inserir outro CPF inválido? (s/n): ").strip().lower()
    if resposta == 's':
        inserir_invalido()

# funcao da arvore mostra cpfs que precisam validar do masi antigo ao mais novo
# arvore avl para balanceamento 
# funcao de anotar a altura da arvore avl
def altura(no:Optional["arv"]):
    if no == None:
        return 0
    else:
        return no.altura

# funcao balancear a altura da arvore avl
def balancear(no:Optional["arv"]):
    if no == None:
        return 0
    else:
        return altura(no.esquerda) - altura(no.direita)

# funcao de atualizar a altura da arvore avl
def atualizarAltura(no:Optional["arv"]):
    no.altura = 1 + max(altura(no.esquerda),altura(no.direita))

# funcao de rotacao esquerda simples da arvore avl
def rotacao_s_esquerda(x:Optional["arv"]) -> "arv":
    y = x.direita
    t2 = y.esquerda

    y.esquerda = x
    x.direita = t2

    atualizarAltura(x)
    atualizarAltura(y)
    return y

# funcao de rotacao simples a direita da arvore avl
def rotacao_s_direita(y:Optional["arv"]) -> "arv":
    x = y.esquerda
    t2 = x.direita

    x.direita = y
    y.esquerda = t2

    atualizarAltura(y)
    atualizarAltura(x)
    return x

# funcao rotacao dupla esquerda da arvore avl
def rotacao_esquerda_direita(no:Optional["arv"]) -> "arv":
    no.esquerda = rotacao_s_esquerda(no.esquerda)
    return rotacao_s_direita(no)

# funcao de rotacao dupla direita na arvore avl
def rotacao_direita_esquerda(no:Optional["arv"]) -> "arv":
    no.direita = rotacao_s_direita(no.direita)
    return rotacao_s_esquerda(no)

# funcao reavaliacao de cpf ....
def reorganizar():
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf FROM cpf_invalido ORDER BY data_cpf ASC")
    verificar = cursor.fetchall()
    
    if not verificar:
        print("Nenhum CPF inválido encontrado.")
        return [] 
    
    lista = [linha[0] for linha in verificar]
    print(f"Encontrados {len(lista)} CPFs invalidos para reorganizacao.")
    return lista

# funcao de decisao de rotacao da arveore avl
def balance(no: Optional["arv"]) -> "arv":
    fb = balancear(no)

    if fb > 1 and balancear(no.esquerda) >= 0:
        return rotacao_s_direita(no)

    if fb > 1 and balancear(no.esquerda) < 0:
        return rotacao_esquerda_direita(no)

    if fb < -1 and balancear(no.direita) <= 0:
        return rotacao_s_esquerda(no)

    if fb < -1 and balancear(no.direita) > 0:
        return rotacao_direita_esquerda(no)

    return no

# funcao insercao da arvore avl
# chamando a funcao reorganizar dentro de inserir
def inserir(no:Optional["arv"],numero) -> "avl":
    if no == None:
        return arv(numero)

    if numero < no.informacao:
        no.esquerda = inserir(no.esquerda,numero)
    else:
        no.direita = inserir(no.direita,numero)

    atualizarAltura(no)
    return balance(no)

# funcao de imprimir arvore avl
def arvore_kali(novoNo:Optional["arv"],prefixo="",ultimo = True):
    if novoNo != None:
        print(prefixo + ("└── " if ultimo else "├── ") + str(novoNo.informacao))
        novoPrefixo = prefixo + ("   "if ultimo else "|  " )
        filhos = []
        if novoNo.esquerda:
            filhos.append(novoNo.esquerda)
        if novoNo.direita:
            filhos.append(novoNo.direita)
        for i,filho in enumerate(filhos):
            arvore_kali(filho,novoPrefixo , i == len(filhos) - 1)

# funcao de adcionar na lista para fazer a busca 
def inserirInicioFila(inicioFila: Optional["linkd_list"], arvore:"arv") -> "linkd_list":
    novoNo = linkd_list()
    novoNo.informacao2 = arvore
    novoNo.proximoNo = inicioFila
    return novoNo
#
def adicionar_invalidos_na_lista(inicioFila: Optional["linkd_list"]) -> "linkd_list":
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf FROM cpf_invalido")
    invalidos = cursor.fetchall()
    
    for cpf in invalidos:
        numero = int(cpf[0])
        arvoreCpf = arv(informacao= numero)
        inicioFila = inserirInicioFila(inicioFila,arvoreCpf)
    
    return inicioFila
#
def adicionar_validos_na_lista(inicioFila: Optional["linkd_list"]) -> "linkd_list":
    cursor = conexao.cursor()
    cursor.execute("SELECT cpf FROM meu_banco")
    validos = cursor.fetchall()
    
    for cpf in validos:
        numero = int(cpf[0])
        arvoreCpf = arv(informacao=numero)  
        inicioFila = inserirInicioFila(inicioFila, arvoreCpf)
    
    return inicioFila

# funcao de busca binaria
def busca_binaria(inicioFila: Optional["linkd_list"], procurado: int) -> bool:
    lista = []
    atual = inicioFila
    
    while atual is not None:
        if atual.informacao2 is not None:
            lista.append(atual.informacao2.informacao)
        atual = atual.proximoNo
    
    if not lista:
        return False  
    lista.sort()
    
    esquerda = 0
    direita = len(lista) - 1
    
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        
        if lista[meio] == procurado:
            return True
        elif lista[meio] < procurado:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return False


def main():
    escolha = menu()
    while escolha != 6:
        if escolha == 1:
            mostrar()
        #................    
        elif escolha == 2:
            inserir_invalido()
        #................    
        elif escolha == 3:
            lista_cpf = reorganizar()
            if lista_cpf:
                arvore_temp = None
                for cpf in lista_cpf:
                    try:
                        arvore_temp = inserir(arvore_temp, int(cpf))
                    except ValueError:
                        print(f"CPF invalido ignorado: {cpf}")
                print("arvore AVL dos CPFs:")
                arvore_kali(arvore_temp)
            else:
                print("Nenhum CPF para exibir.")
        #................        
        elif escolha == 4:
            lista_completa = None
            lista_completa = adicionar_invalidos_na_lista(lista_completa)
            lista_completa = adicionar_validos_na_lista(lista_completa)
            
            procurar = int(input("Digite o CPF para buscar: "))
            if busca_binaria(lista_completa, procurar):
                print(f"CPF {procurar} encontrado!")
            else:
                print(f"CPF {procurar} nao encontrado!")
        #................        
        elif escolha == 5:
            validar_com_cpp()
        #................    
        elif escolha == 6:
            break
        
        escolha = menu()

if __name__ == "__main__":
    main()

