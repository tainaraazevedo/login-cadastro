import sqlite3
from sqlite3 import Error

# Nome do arquivo do banco de dados
DB_FILE = 'clientes_interativo.db'


# --- 1. FUNÇÕES DE INFRAESTRUTURA ---

def criar_conexao(db_file):
    """Cria uma conexão com o banco de dados SQLite."""
    conn = None
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except Error as e:
        print(f"❌ Erro ao conectar ao banco de dados: {e}")
        return None


def criar_tabela(conn):
    """Cria a tabela de clientes se não existir."""
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                telefone TEXT
            );
        """)
        conn.commit()
    except Error as e:
        print(f"❌ Erro ao criar a tabela: {e}")


# --- 2. OPERAÇÕES CRUD (Adaptadas para Interface) ---

def operacao_criar_cliente(conn):
    """Solicita dados e insere um novo cliente."""
    print("\n--- ➕ INSERIR NOVO CLIENTE ---")
    nome = input("Digite o nome: ")
    email = input("Digite o e-mail: ")
    telefone = input("Digite o telefone (opcional): ")

    sql = ''' INSERT INTO clientes(nome, email, telefone)
              VALUES(?, ?, ?) '''
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nome, email, telefone))
        conn.commit()
        print(f"✅ Cliente '{nome}' inserido com sucesso. ID: {cursor.lastrowid}")
    except sqlite3.IntegrityError:
        print("❌ Erro: O e-mail já existe. Tente novamente.")
    except Error as e:
        print(f"❌ Erro ao inserir cliente: {e}")


def operacao_consultar_clientes(conn):
    """Seleciona e exibe todos os clientes."""
    sql = "SELECT id, nome, email, telefone FROM clientes"
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        clientes = cursor.fetchall()

        print("\n--- 📖 LISTA DE CLIENTES ---")
        if not clientes:
            print("Nenhum cliente encontrado.")
            return

        print("{:<5} {:<20} {:<30} {:<15}".format("ID", "Nome", "E-mail", "Telefone"))
        print("-" * 70)

        for cliente in clientes:
            print("{:<5} {:<20} {:<30} {:<15}".format(cliente[0], cliente[1], cliente[2], cliente[3]))
        print("-" * 70)

    except Error as e:
        print(f"❌ Erro ao consultar clientes: {e}")


def operacao_atualizar_cliente(conn):
    """Solicita o ID e os novos dados para atualizar um cliente."""
    print("\n--- ✏️ ATUALIZAR CLIENTE ---")
    try:
        id_cliente = int(input("Digite o ID do cliente que deseja atualizar: "))
    except ValueError:
        print("❌ ID inválido. Por favor, digite um número.")
        return

    # Pergunta os dados, permitindo que fiquem vazios para não atualizar
    nome = input("Novo nome (deixe vazio para manter): ")
    email = input("Novo e-mail (deixe vazio para manter): ")
    telefone = input("Novo telefone (deixe vazio para manter): ")

    campos = []
    valores = []

    if nome:
        campos.append("nome = ?")
        valores.append(nome)
    if email:
        campos.append("email = ?")
        valores.append(email)
    if telefone:
        campos.append("telefone = ?")
        valores.append(telefone)

    if not campos:
        print("⚠️ Nenhum dado fornecido para atualização.")
        return

    sql = f"UPDATE clientes SET {', '.join(campos)} WHERE id = ?"
    valores.append(id_cliente)

    try:
        cursor = conn.cursor()
        cursor.execute(sql, tuple(valores))
        conn.commit()
        if cursor.rowcount > 0:
            print(f"✅ Cliente com ID {id_cliente} atualizado com sucesso.")
        else:
            print(f"⚠️ Nenhum cliente encontrado com ID {id_cliente}.")
    except sqlite3.IntegrityError:
        print("❌ Erro: O novo e-mail já existe. Tente outro e-mail.")
    except Error as e:
        print(f"❌ Erro ao atualizar cliente: {e}")


def operacao_deletar_cliente(conn):
    """Solicita o ID e deleta um cliente."""
    print("\n--- 🗑️ DELETAR CLIENTE ---")
    try:
        id_cliente = int(input("Digite o ID do cliente que deseja deletar: "))
    except ValueError:
        print("❌ ID inválido. Por favor, digite um número.")
        return

    sql = 'DELETE FROM clientes WHERE id=?'
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_cliente,))
        conn.commit()
        if cursor.rowcount > 0:
            print(f"✅ Cliente com ID {id_cliente} excluído com sucesso.")
        else:
            print(f"⚠️ Nenhum cliente encontrado com ID {id_cliente} para excluir.")
    except Error as e:
        print(f"❌ Erro ao deletar cliente: {e}")


# --- 3. FUNÇÃO PRINCIPAL DE INTERAÇÃO (MENU) ---

def menu_principal():
    """Exibe o menu e gerencia a navegação."""
    conn = criar_conexao(DB_FILE)

    if conn is None:
        print("Não foi possível iniciar a aplicação. Verifique o erro acima.")
        return

    criar_tabela(conn)

    while True:
        print("\n==============================")
        print(" SISTEMA CRUD DE CLIENTES (SQLite)")
        print("==============================")
        print("1. ➕ Inserir Novo Cliente (CREATE)")
        print("2. 📖 Listar Clientes (READ)")
        print("3. ✏️ Atualizar Cliente (UPDATE)")
        print("4. 🗑️ Deletar Cliente (DELETE)")
        print("5. 🚪 Sair")
        print("------------------------------")

        escolha = input("Escolha uma opção (1-5): ")

        if escolha == '1':
            operacao_criar_cliente(conn)
        elif escolha == '2':
            operacao_consultar_clientes(conn)
        elif escolha == '3':
            operacao_atualizar_cliente(conn)
        elif escolha == '4':
            operacao_deletar_cliente(conn)
        elif escolha == '5':
            conn.close()
            print("\n👋 Programa encerrado. Conexão com o banco de dados fechada.")
            break
        else:
            print("Opção inválida. Tente novamente.")


# --- INÍCIO DO PROGRAMA ---
if __name__ == '__main__':
    menu_principal()