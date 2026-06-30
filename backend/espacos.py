import sqlite3

conexao = sqlite3.connect("database.db")

cursor = conexao.cursor()

cursor.execute("""
INSERT INTO espacos(nome, tipo, endereco, valor_hora, disponivel)

VALUES
('Arena Society', 'Futebol Society', 'Rua das Palmeiras', 120, 'Sim'),
('Ginásio Municipal', 'Basquete', 'Av. Central', 80, 'Sim'),
('Quadra de Tênis', 'Tênis', 'Rua das Flores', 60, 'Sim'),
('Arena de Vôlei', 'Vôlei', 'Praça Esportiva', 70, 'Sim'),
('Campo Municipal', 'Futebol', 'Av. Brasil', 150, 'Sim')
""")

conexao.commit()

conexao.close()

print("Espaços cadastrados com sucesso!")