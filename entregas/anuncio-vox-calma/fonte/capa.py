import video as v
from PIL import Image
v.L.clear(); v.leg(1466,64,99,('Você pede calma.',1)); v.leg(1546,64,99,('A briga cresce.',1))
Image.fromarray(v.quadro(round(8.4*30))[...,:3]).save('../capa.png')
