import pygame
import sys
from pascalina_lib import InputBox, Pascalina, error,mensaje, dibujar_cuadricula, ANCHO,ALTO

# --- Constantes ---
COLOR_FONDO = (20, 20, 40) #Azul obscuro

# Inicializar Pygame
pygame.init()

screen = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Simula una Pascalina para no usar suma")
font = pygame.font.Font(None, 32)
clock = pygame.time.Clock()

pascalina = Pascalina()
pregunta = InputBox()
numero = None
estatus = "primer"
jugar = True

while jugar:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        str_input = pregunta.handle_input(event)

        if str_input is not None:

            if estatus!="continuar_o_salir":
                try:
                    numero = int(str_input)
                    if numero < 0:
                        error("¡Error! Solo se permiten números naturales. Intenta de nuevo.", screen, font)
                        continue

                    if estatus == "primer":
                        estatus = "segundo"
                    elif estatus == "segundo":
                        estatus = "continuar_o_salir"
                except ValueError:
                    error("¡Error! No es un número válido. Intenta de nuevo.", screen, font)
                    estatus = "primer"
            elif str_input.lower() == "s":
                pascalina.reiniciar()
                estatus = "primer"
                numero = None
            elif str_input.lower() == "n":
                jugar = False
                break
            
            
    screen.fill(COLOR_FONDO)

    # inicia Zona de dibujo

    dibujar_cuadricula(screen, 20)

    pascalina.Dibujar(screen)
       
    if numero is not None:
        pascalina.sumar(numero, screen, clock, COLOR_FONDO, dibujar_cuadricula)
        numero = None
    elif estatus == "continuar_o_salir":
        resultado =pascalina.resultado()
        mensaje(f"Total: {int(resultado)}", screen, font)
        
        pregunta.input(f"¿Deseas continuar (s=Si,n=No) ? (s/n) ", screen, font,(50, ALTO - 50))
    else:
        pregunta.input(f"Dame el {estatus} número natural para sumar: ", screen, font,(50, ALTO - 100))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()