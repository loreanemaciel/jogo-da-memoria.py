#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧠 JOGO DE MEMÓRIA - Memory Master
Um jogo de memória interativo com múltiplos níveis de dificuldade
Desenvolvido em Python com interface de terminal colorida
"""

import random
import time
import os
import sys
from typing import List, Tuple

# Códigos ANSI para cores
class Cores:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    VERMELHO = '\033[91m'
    VERDE = '\033[92m'
    AMARELO = '\033[93m'
    AZUL = '\033[94m'
    MAGENTA = '\033[95m'
    CIANO = '\033[96m'
    BRANCO = '\033[97m'
    CINZA = '\033[90m'
    BG_VERDE = '\033[102m'
    BG_VERMELHO = '\033[101m'
    BG_AZUL = '\033[104m'


class JogoMemoria:
    """Classe principal do jogo de memória"""
    
    # Emojis temáticos para diferentes níveis
    TEMAS = {
        'frutas': ['🍎', '🍊', '🍋', '🍌', '🍉', '🍇', '🍓', '🍑', '🍒', '🥝', '🥥', '🍍'],
        'animais': ['🐶', '🐱', '🐭', '🐹', '🐰', '🦊', '🐻', '🐼', '🐨', '🐯', '🦁', '🐮'],
        'espaço': ['🌟', '⭐', '🌙', '☀️', '🪐', '🌍', '🚀', '🛸', '👽', '🌌', '☄️', '🌠'],
        'oceano': ['🐠', '🐟', '🐡', '🦈', '🐙', '🦑', '🦀', '🦞', '🐚', '🐬', '🐳', '🦭']
    }
    
    DIFICULDADES = {
        1: {'nome': 'Fácil', 'pares': 6, 'tempo_visualizacao': 3},
        2: {'nome': 'Médio', 'pares': 8, 'tempo_visualizacao': 2},
        3: {'nome': 'Difícil', 'pares': 10, 'tempo_visualizacao': 1.5},
        4: {'nome': 'Extremo', 'pares': 12, 'tempo_visualizacao': 1}
    }
    
    def __init__(self):
        self.tabuleiro: List[str] = []
        self.revelado: List[bool] = []
        self.pares_encontrados: int = 0
        self.tentativas: int = 0
        self.pontuacao: int = 0
        self.dificuldade: int = 1
        self.tema: str = 'frutas'
        self.tempo_inicio: float = 0
        
    def limpar_tela(self):
        """Limpa a tela do terminal"""
        # Apenas para fins de teste no ambiente do sandbox, vou comentar o os.system
        # Para você, é importante manter para limpar a tela
        # os.system('clear' if os.name != 'nt' else 'cls')
        print("\n" * 50) # Simula a limpeza de tela para ambientes que não suportam

    
    def exibir_titulo(self):
        """Exibe o título do jogo"""
        print(f"\n{Cores.BOLD}{Cores.CIANO}{'='*60}{Cores.RESET}")
        print(f"{Cores.BOLD}{Cores.AMARELO}{'🧠 MEMORY MASTER - JOGO DE MEMÓRIA 🧠':^60}{Cores.RESET}")
        print(f"{Cores.BOLD}{Cores.CIANO}{'='*60}{Cores.RESET}\n")
    
    def escolher_tema(self):
        """Permite ao jogador escolher o tema"""
        self.limpar_tela()
        self.exibir_titulo()
        print(f"{Cores.BOLD}{Cores.MAGENTA}🎨 ESCOLHA UM TEMA:{Cores.RESET}\n")
        
        temas_lista = list(self.TEMAS.keys())
        for i, tema in enumerate(temas_lista, 1):
            exemplos = ' '.join(self.TEMAS[tema][:6])
            print(f"{Cores.AMARELO}{i}.{Cores.RESET} {tema.capitalize()}: {exemplos}")
        
        while True:
            try:
                escolha = input(f"\n{Cores.VERDE}Digite o número do tema (1-{len(temas_lista)}): {Cores.RESET}")
                escolha = int(escolha)
                if 1 <= escolha <= len(temas_lista):
                    self.tema = temas_lista[escolha - 1]
                    break
                else:
                    print(f"{Cores.VERMELHO}❌ Opção inválida!{Cores.RESET}")
            except ValueError:
                print(f"{Cores.VERMELHO}❌ Digite um número válido!{Cores.RESET}")
    
    def escolher_dificuldade(self):
        """Permite ao jogador escolher a dificuldade"""
        self.limpar_tela()
        self.exibir_titulo()
        print(f"{Cores.BOLD}{Cores.MAGENTA}⚡ ESCOLHA A DIFICULDADE:{Cores.RESET}\n")
        
        for nivel, info in self.DIFICULDADES.items():
            print(f"{Cores.AMARELO}{nivel}.{Cores.RESET} {info['nome']} - "
                  f"{info['pares']} pares ({info['pares']*2} cartas) - "
                  f"Tempo de visualização: {info['tempo_visualizacao']}s")
        
        while True:
            try:
                escolha = input(f"\n{Cores.VERDE}Digite o número da dificuldade (1-4): {Cores.RESET}")
                escolha = int(escolha)
                if escolha in self.DIFICULDADES:
                    self.dificuldade = escolha
                    break
                else:
                    print(f"{Cores.VERMELHO}❌ Opção inválida!{Cores.RESET}")
            except ValueError:
                print(f"{Cores.VERMELHO}❌ Digite um número válido!{Cores.RESET}")
    
    def inicializar_jogo(self):
        """Inicializa o tabuleiro do jogo"""
        num_pares = self.DIFICULDADES[self.dificuldade]['pares']
        simbolos = self.TEMAS[self.tema][:num_pares]
        
        # Cria pares e embaralha
        self.tabuleiro = simbolos * 2
        random.shuffle(self.tabuleiro)
        
        # Inicializa estado de revelação
        self.revelado = [False] * len(self.tabuleiro)
        self.pares_encontrados = 0
        self.tentativas = 0
        self.pontuacao = 1000
        self.tempo_inicio = time.time()
    
    def calcular_dimensoes(self) -> Tuple[int, int]:
        """Calcula as dimensões do tabuleiro"""
        total_cartas = len(self.tabuleiro)
        # Tenta fazer um tabuleiro o mais quadrado possível
        colunas = int(total_cartas ** 0.5)
        while total_cartas % colunas != 0:
            colunas += 1
        linhas = total_cartas // colunas
        return linhas, colunas
    
    def exibir_tabuleiro(self, posicoes_temporarias: List[int] = None):
        """Exibe o tabuleiro atual"""
        if posicoes_temporarias is None:
            posicoes_temporarias = []
        
        linhas, colunas = self.calcular_dimensoes()
        
        print(f"\n{Cores.BOLD}{Cores.AZUL}Tema: {self.tema.capitalize()} | "
              f"Dificuldade: {self.DIFICULDADES[self.dificuldade]['nome']} | "
              f"Tentativas: {self.tentativas} | "
              f"Pares encontrados: {self.pares_encontrados}/{len(self.tabuleiro)//2}{Cores.RESET}\n")
        
        # Cabeçalho com números das colunas
        print("    ", end="")
        for col in range(colunas):
            print(f"{Cores.CIANO}{col+1:^5}{Cores.RESET}", end="")
        print("\n")
        
        # Exibe o tabuleiro
        for linha in range(linhas):
            print(f"{Cores.CIANO}{linha+1:^3}{Cores.RESET} ", end="")
            for col in range(colunas):
                idx = linha * colunas + col
                
                if self.revelado[idx]:
                    # Carta já encontrada - fundo verde
                    print(f"{Cores.BG_VERDE}{Cores.BOLD} {self.tabuleiro[idx]}  {Cores.RESET}", end="")
                elif idx in posicoes_temporarias:
                    # Carta temporariamente revelada - fundo azul
                    print(f"{Cores.BG_AZUL}{Cores.BOLD} {self.tabuleiro[idx]}  {Cores.RESET}", end="")
                else:
                    # Carta oculta
                    print(f"{Cores.CINZA}[{idx+1:^2}]{Cores.RESET}", end="")
            print()
        print()
    
    def obter_posicao(self, mensagem: str) -> int:
        """Obtém uma posição válida do jogador"""
        while True:
            try:
                pos = input(f"{Cores.VERDE}{mensagem}{Cores.RESET}")
                pos = int(pos) - 1
                
                if 0 <= pos < len(self.tabuleiro):
                    if not self.revelado[pos]:
                        return pos
                    else:
                        print(f"{Cores.AMARELO}⚠️  Essa carta já foi encontrada!{Cores.RESET}")
                else:
                    print(f"{Cores.VERMELHO}❌ Posição inválida!{Cores.RESET}")
            except ValueError:
                print(f"{Cores.VERMELHO}❌ Digite um número válido!{Cores.RESET}")
            except KeyboardInterrupt:
                print(f"\n{Cores.AMARELO}Jogo interrompido!{Cores.RESET}")
                sys.exit(0)
    
    def jogar_turno(self):
        """Executa um turno do jogo"""
        self.limpar_tela()
        self.exibir_titulo()
        self.exibir_tabuleiro()
        
        # Primeira carta
        print(f"{Cores.BOLD}{Cores.MAGENTA}🎯 Escolha a primeira carta:{Cores.RESET}")
        pos1 = self.obter_posicao("Digite a posição: ")
        
        self.limpar_tela()
        self.exibir_titulo()
        self.exibir_tabuleiro([pos1])
        
        # Segunda carta
        print(f"{Cores.BOLD}{Cores.MAGENTA}🎯 Escolha a segunda carta:{Cores.RESET}")
        while True:
            pos2 = self.obter_posicao("Digite a posição: ")
            if pos2 != pos1:
                break
            print(f"{Cores.AMARELO}⚠️  Escolha uma carta diferente!{Cores.RESET}")
        
        self.tentativas += 1
        
        # Mostra ambas as cartas
        self.limpar_tela()
        self.exibir_titulo()
        self.exibir_tabuleiro([pos1, pos2])
        
        # Verifica se são iguais
        if self.tabuleiro[pos1] == self.tabuleiro[pos2]:
            print(f"{Cores.VERDE}{Cores.BOLD}✅ PARABÉNS! Você encontrou um par!{Cores.RESET}")
            self.revelado[pos1] = True
            self.revelado[pos2] = True
            self.pares_encontrados += 1
            self.pontuacao += 50
        else:
            print(f"{Cores.VERMELHO}{Cores.BOLD}❌ Não foi dessa vez! As cartas são diferentes.{Cores.RESET}")
            self.pontuacao -= 5
        
        tempo_vis = self.DIFICULDADES[self.dificuldade]['tempo_visualizacao']
        time.sleep(tempo_vis)
    
    def jogo_terminado(self) -> bool:
        """Verifica se o jogo terminou"""
        return self.pares_encontrados == len(self.tabuleiro) // 2
    
    def exibir_resultado_final(self):
        """Exibe o resultado final do jogo"""
        tempo_total = time.time() - self.tempo_inicio
        minutos = int(tempo_total // 60)
        segundos = int(tempo_total % 60)
        
        self.limpar_tela()
        self.exibir_titulo()
        
        print(f"{Cores.BOLD}{Cores.VERDE}{'🎉 PARABÉNS! VOCÊ VENCEU! 🎉':^60}{Cores.RESET}\n")
        print(f"{Cores.BOLD}{Cores.AMARELO}📊 ESTATÍSTICAS FINAIS:{Cores.RESET}\n")
        print(f"{Cores.CIANO}🎯 Tentativas:{Cores.RESET} {self.tentativas}")
        print(f"{Cores.CIANO}⏱️  Tempo total:{Cores.RESET} {minutos}m {segundos}s")
        print(f"{Cores.CIANO}⭐ Pontuação:{Cores.RESET} {self.pontuacao}")
        print(f"{Cores.CIANO}🏆 Dificuldade:{Cores.RESET} {self.DIFICULDADES[self.dificuldade]['nome']}")
        print(f"{Cores.CIANO}🎨 Tema:{Cores.RESET} {self.tema.capitalize()}")
        
        # Avaliação de desempenho
        pares_total = len(self.tabuleiro) // 2
        eficiencia = (pares_total / self.tentativas) * 100
        
        print(f"\n{Cores.BOLD}{Cores.MAGENTA}📈 AVALIAÇÃO:{Cores.RESET}")
        if eficiencia >= 90:
            print(f"{Cores.VERDE}🌟 EXCEPCIONAL! Memória fotográfica!{Cores.RESET}")
        elif eficiencia >= 70:
            print(f"{Cores.AMARELO}⭐ MUITO BOM! Excelente memória!{Cores.RESET}")
        elif eficiencia >= 50:
            print(f"{Cores.AZUL}👍 BOM! Continue praticando!{Cores.RESET}")
        else:
            print(f"{Cores.VERMELHO}💪 Não desista! A prática leva à perfeição!{Cores.RESET}")
        
        print(f"\n{Cores.BOLD}{Cores.CIANO}{'='*60}{Cores.RESET}\n")
    
    def jogar(self):
        """Loop principal do jogo"""
        while True:
            self.escolher_tema()
            self.escolher_dificuldade()
            self.inicializar_jogo()
            
            # Loop de turnos
            while not self.jogo_terminado():
                self.jogar_turno()
            
            # Exibe resultado final
            self.exibir_resultado_final()
            
            # Pergunta se quer jogar novamente
            resposta = input(f"{Cores.VERDE}Deseja jogar novamente? (s/n): {Cores.RESET}").lower()
            if resposta != 's':
                print(f"\n{Cores.AMARELO}Obrigado por jogar! Até a próxima! 👋{Cores.RESET}\n")
                break


def main():
    """Função principal"""
    try:
        jogo = JogoMemoria()
        jogo.jogar()
    except KeyboardInterrupt:
        print(f"\n\n{Cores.AMARELO}Jogo encerrado. Até logo! 👋{Cores.RESET}\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
