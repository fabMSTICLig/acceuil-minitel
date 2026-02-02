import sys
from time import sleep
import os
import subprocess
import re


from minitel.Minitel import Empty, Sequence
from minitel.constantes import SOMMAIRE, ENVOI, REPETITION
from minitel.ui.ChampTexte import ChampTexte
from minitel.ui.Menu import Menu
from miniui.LogoMASTIC import LogoMASTIC

class FormatUSB():

    def __init__(self, minitel):
        self.minitel=minitel
        self.drives = []
        self.m_drives = Menu(minitel,["Pas de disque"],1, 13)
        self.logo = LogoMASTIC(minitel)


    def affiche(self):
        self.minitel.efface()
        self.logo.affiche(10,1)
        self.minitel.position(1,11)
        self.minitel.envoyer("Appuyez sur REPETITION pour rafraichir la liste des disques")
        self.m_drives.affiche()

    def refresh_drives(self):
        result = subprocess.run(["lsblk","-list","-o","NAME,SIZE"], capture_output=True, text=True).stdout.splitlines()
        p = re.compile(r'sd.\d')
        self.drives = [re.sub(r'\s+', ' ', l) for l in result if p.match(l)]
        self.m_drives.efface()
        if(len(self.drives)==0):
            self.drives.append("Pas de disque")
        self.m_drives = Menu(self.minitel,self.drives,1, 13)
        self.m_drives.affiche()
        self.drives = [d.split(' ') for d in self.drives]

    def executer(self):
        empty=Sequence()
        while True:
            try:
                r = self.minitel.recevoir_sequence(attente=10)
                if( not self.m_drives.gere_touche(r)):
                    if r.egale(REPETITION):
                        self.refresh_drives()
                    elif r.egale(SOMMAIRE):
                        return
                    elif r.egale(ENVOI):
                        drive = self.m_drives.options[self.m_drives.selection]
                        if(drive != "Pas de disque"):
                            drive = drive.split(' ')
                            size = float(drive[1][:-1].replace(',','.'))
                            if(drive[1][-1]=='G'):
                                size = size * 1000
                            elif(drive[1][-1]=='T'):
                                size = size * 1000000
                            elif(drive[1][-1]=='M'):
                                pass
                            else:
                                size=0
                            if(size!=0):
                                exfat = False
                                if(size>4000):
                                    exfat=True
                                self.minitel.position(1,23)
                                self.minitel.envoyer("Voulez vous formater "+drive[0]+" en "+("exfat" if exfat else "vfat")+"? y/N")
                                r=self.minitel.recevoir_sequence()
                                if(r.egale('y')):
                                    self.format(drive[0], exfat)
                                else:
                                    self.minitel.efface('ligne')

            except Empty:
                pass
    def format(self, drive, exfat):
        cmd = ['sudo', 'mkfs.vfat', '-n', 'MASTIC', '/dev/'+drive]
        if(exfat):
            cmd = ['sudo', 'mkfs.exfat', '-L', 'MASTIC', '/dev/'+drive]
        self.minitel.position(1,23)
        self.minitel.efface('ligne')
        self.minitel.envoyer("Formatage en cours ")
        self.minitel.curseur(True)
        subprocess.run(['umount', '/dev/'+drive])
        subprocess.run(cmd)
        self.minitel.curseur(False)
        self.minitel.position(1,23)
        self.minitel.efface('ligne')
        self.minitel.envoyer("Formatage terminé")

def executer(minitel):
    app = FormatUSB(minitel)
    app.affiche()
    app.executer()
