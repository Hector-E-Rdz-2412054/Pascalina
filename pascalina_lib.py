import pygame
import sys
import os # Importar el módulo os para manejo de rutas

# --- Constantes ---
ANCHO, ALTO = 800, 600
COLOR_TEXTO = (230, 230, 230)
COLOR_ERROR = (255, 60, 60)
TAMANO_FUENTE = 32
ANGULO_GIRO_ANIMACION = 1  # grados/segundo
VALORES_POSICIONALES = ["Centenas de millar","Decenas de millar","Unidades de millar","Centenas","Decenas","Unidades"]


# Dibuja una cuadrícula de fondo para referencia visual.
def dibujar_cuadricula(screen, celda_tamano=20):
    for x in range(0, ANCHO, celda_tamano):
        pygame.draw.line(screen, (50, 50, 70), (x, 0), (x, ALTO), 1)
    for y in range(0, ALTO, celda_tamano):
        pygame.draw.line(screen, (50, 50, 70), (0, y), (ANCHO, y), 1)
    for x in range(0, ANCHO, celda_tamano * 5):
        pygame.draw.line(screen, (70, 70, 90), (x, 0), (x, ALTO), 2)
    for y in range(0, ALTO, celda_tamano * 5):
        pygame.draw.line(screen, (70, 70, 90), (0, y), (ANCHO, y), 2)

# Muestra un mensaje de error en la pantalla y espera 2 segundos.
def error(texto, screen, font, pos= (50, ALTO - 100)):
    original_screen = screen.copy()
    mensaje(texto,screen,font,COLOR_ERROR,pos)
    pygame.display.flip()
    pygame.time.wait(2000)
    screen.blit(original_screen, (0, 0))
    pygame.display.flip()

# Muestra un mensaje de error en la pantalla y espera 2 segundos.
def mensaje(texto, screen, font,color=COLOR_TEXTO, pos= (50, ALTO - 100)):
    mensaje_surface = font.render(texto, True, color)
    screen.blit(mensaje_surface, pos)


#Carga y procesa una imagen para su uso en Pygame.
def cargar_imagen(path, escala=1.0):
    # Construir la ruta completa de la imagen relativa al directorio del script
    base_dir = os.path.dirname(__file__)
    full_path = os.path.join(base_dir, path)

    try:
        imagen = pygame.image.load(path).convert()
        size = imagen.get_size()
        color_original = imagen.get_at((0, 0))
        imagen.set_colorkey(color_original)
        
        superficie_transparente = pygame.Surface(size, pygame.SRCALPHA)
        superficie_transparente.blit(imagen, (0, 0))
        
        pixarray = pygame.PixelArray(superficie_transparente)
        pixarray.replace((0, 0, 0, 0), (0, 0, 0, 255))
        del pixarray
        
        if escala != 1.0:
            w = int(imagen.get_width() * escala)
            h = int(imagen.get_height() * escala)
            imagen = pygame.transform.scale(imagen, (w, h))
            
        return imagen
    except pygame.error as e: # Capturar errores específicos de Pygame
        print(f"Error al cargar la imagen '{full_path}': {e}")
        return None
    except Exception as e: # Capturar otros posibles errores
        print(f"Ocurrió un error inesperado al cargar la imagen '{full_path}': {e}")
        return None

# Simula un input parecido al de python
class InputBox:
    def __init__(self):
        self.text = ''
        self.activo = False

    def handle_input(self, event):
        if not self.activo:
            self.text = ''
            self.activo = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.activo = False
                return self.text
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                if event.unicode.isprintable():
                    self.text += event.unicode
        return None

    def input(self, prompt,screen, font, pos=(50, ALTO - 100)):
        if self.activo:
            full_prompt = f"{prompt}{self.text}"
            prompt_surface = font.render(full_prompt, True, COLOR_TEXTO)
            screen.blit(prompt_surface, pos)
            if pygame.time.get_ticks() % 1000 < 500:
                cursor_x = pos[0] + prompt_surface.get_width()
                pygame.draw.line(screen, COLOR_TEXTO, (cursor_x, pos[1]), 
                                (cursor_x, pos[1] + TAMANO_FUENTE), 2)

#Gira los engranes.
class Girador:
    ANGULO_PASO = 36  # Cada diente representa un giro de 36°. Son 10 dientes paso= 360/10 = 36 grados por diente
    def __init__(self,id, imagen, x, y,sentido_horario=True):
        self.imagen = imagen
        self.id = id
        self.x = x
        self.y = y
        self.angulo = 0
        self.angulo_animacion  = ANGULO_GIRO_ANIMACION if sentido_horario else -ANGULO_GIRO_ANIMACION
        self.sentido_horario = sentido_horario
        self.rect = self.imagen.get_rect(center=(x, y))
    
    def girar(self):
        self.angulo += self.angulo_animacion

    def valor(self):
        #tolerancia = 0.001
        angulo_normalizado = self.angulo % 360
        numero = int(round(angulo_normalizado / self.ANGULO_PASO))
        return numero


    def dibujar(self, screen):
        imagen_rotada = pygame.transform.rotate(self.imagen, -self.angulo)
        rect_rotado = imagen_rotada.get_rect(center=self.rect.center)
        screen.blit(imagen_rotada, rect_rotado)

# Clase principal que simula una Pascalina.
class Pascalina:
    def __init__(self, num_ruedas=6):
        self.ruedas = num_ruedas
        self.img_engrane = cargar_imagen("Engrane75.png", escala=1.0)
        self.img_acarreo = cargar_imagen("Acarreo75.png", escala=1.0)
        
        if self.img_engrane is None or self.img_acarreo is None:
            # Manejar el caso de que la imagen no se cargue.
            sys.exit()
        self.engranes=[Girador(i+1,self.img_engrane, 67 +  i*134, ALTO //2,True)  for i in range(num_ruedas)]
        self.acarreos=[Girador(i+1,self.img_acarreo, 150 + i*134, ALTO //2 - 92,False)  for i in range(num_ruedas-1)]

    def reiniciar(self):
        for engrane in self.engranes:
            engrane.angulo = 0
            
        for acarreo in self.acarreos:
            acarreo.angulo = 0


    def girar_rueda(self, valor_posicional, giros, screen, clock, color_fondo, func_dibujar_cuadricula):

        if valor_posicional>=0:
            engrane = self.engranes[valor_posicional]

            if (valor_posicional>0):
                acarreo = self.acarreos[valor_posicional-1]
    
            for _ in range(giros):
                while True:
                    # Limpiar y redibujar toda la escena en cada frame de la animación
                    screen.fill(color_fondo)
                    func_dibujar_cuadricula(screen)
                    self.Dibujar(screen) # Dibuja todos los engranes y acarreos

                    engrane.girar()
                    engrane.dibujar(screen)

                    if (valor_posicional>0):
                        acarreo.girar() 
                        acarreo.dibujar(screen)

                    pygame.display.flip()
                    clock.tick(60)

                    if engrane.angulo % 360 == 0:
                       # self.girar_rueda(valor_posicional-1,1,screen,clock)
                        self.girar_rueda(valor_posicional - 1, 1, screen, clock, color_fondo, func_dibujar_cuadricula)
                   
                    if engrane.angulo%36==0:
                        break

    def sumar(self, numero, screen, clock, color_fondo, func_dibujar_cuadricula):
        for i in range(self.ruedas):
            if numero == 0:
                break

            digito = numero % 10
            
            #colocar el digito de derecha a izquierda
            valor_posicional = (self.ruedas-i)-1  #indexo el valor posicional de ruedas-1 .. 0
            self.girar_rueda(valor_posicional, digito, screen, clock, color_fondo, func_dibujar_cuadricula)
                        
            numero //= 10  # Mover al siguiente dígito    
            valor_posicional -= 1

    def resultado(self):
        return ''.join(str(engrane.valor()) for engrane in self.engranes);

    def Dibujar(self, screen):
        for engrane in self.engranes:
            engrane.dibujar(screen)
        
        for acarreo in self.acarreos:
            acarreo.dibujar(screen)
