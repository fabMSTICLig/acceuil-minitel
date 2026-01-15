#!/usr/bin/env python
# -*- coding: utf-8 -*-

from minitel.Minitel import Minitel, Empty, Sequence
from minitel.ImageMinitel import ImageMinitel
from minitel.constantes import ENVOI
from minitel.ui.Menu import Menu
from miniui.LogoMASTIC import LogoMASTIC
from PIL import Image
from time import sleep

import importlib
import glob
from pathlib import Path

apps = []
appsLabel = []

for appFile in glob.glob("apps/*.py"):
    appName = Path(appFile).stem
    apps.append(importlib.import_module('apps.'+appName))
    appsLabel.append(appName)


minitel = Minitel(peripherique = '/dev/ttyUSB0')

minitel.deviner_vitesse()
minitel.identifier()
minitel.definir_vitesse(4800)
minitel.definir_mode('VIDEOTEX')
minitel.configurer_clavier(etendu = True, curseur = False, minuscule = True)
minitel.echo(False)
minitel.curseur(False)

logo = LogoMASTIC(minitel)

minitel.sortie.join()
minitel.semigraphique(actif=False)
menu = Menu(minitel, appsLabel, 10, 10)


minitel.efface()
logo.affiche(10,1)
menu.affiche()
empty=Sequence()
while True:
    try:
        r = minitel.recevoir_sequence(attente=10)
        if( not menu.gere_touche(r)):
            if r.egale(ENVOI):
                apps[menu.selection].executer(minitel)
                minitel.efface('vraimenttout')
                minitel.curseur(False)
                logo.affiche(10,1)
                menu.affiche()
    except Empty:
        minitel.position(24,0)

minitel.close()
