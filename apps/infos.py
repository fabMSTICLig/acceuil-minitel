from minitel.Minitel import Minitel, Empty, Sequence
from minitel.ui.Menu import Menu
from minitel.constantes import ENVOI, SOMMAIRE, SUITE, RETOUR
import json
import serial
import textwrap
import glob

def erreur(err):
    minitel.position(1,25)
    minitel.efface('ligne')
    minitel.envoyer("ERREUR !! : "+ err)


class StatusBar:
    
    def __init__(self, minitel):
        self.tel=minitel

    def affiche(self):
        self.tel.curseur(False)
        self.tel.position(24,0)
        self.tel.envoyer("Début")
        self.tel.effet(inversion = True)
        self.tel.envoyer("SOMMAIRE")
        self.tel.effet(inversion = False)

    def showChoix(self, end):
        self.tel.position(1,0)
        if end:
            self.tel.curseur(False)
            self.tel.envoyer("Fin !  ")
        else:
            self.tel.envoyer("Choix:.")
        self.tel.position(16,0)
        self.tel.envoyer("OK")
        self.tel.effet(inversion = True)
        self.tel.envoyer("ENVOI")
        self.tel.effet(inversion = False)
        if not end:
            self.tel.position(7,0)
            self.tel.curseur(True)

    def changeChoix(self, ch):
        self.tel.position(7,0)
        self.tel.envoyer(str(ch))
        self.tel.position(7,0)

    def showSuite(self):
        self.tel.curseur(False)
        self.tel.position(1,0)
        self.tel.effet(inversion = True)
        self.tel.envoyer("SUITE")
        self.tel.effet(inversion = False)
        self.tel.envoyer("                 ")

class Story:

    def __init__(self, minitel, filename):
        self.DECINC = 3
        self.LENPAGE = 23

        self.sb = StatusBar(minitel)
        self.selch = 0
        self.story = json.load(open(filename))
        self.tel=minitel
        self.currentPage=None
        self.startch = 24

        self.lines = []
        self.endline = 0
        self.creditsShowed=False

    def isEnd(self):
        return 'choices' not in self.currentPage

    def initPage(self,pagename):
        if pagename not in self.story["pages"]:
            erreur("Page inconne "+pagename)
            return
        self.currentPage=self.story["pages"][pagename]
        self.lines = textwrap.wrap(self.currentPage['text'],38)

        if(not self.isEnd()):
            self.lines.append("")
            self.lines.append("")
            self.lines.append("")
            
            numch = 1
            for ch in self.currentPage['choices']:
                self.lines=self.lines+textwrap.wrap("["+str(numch)+"] "+ch['text'],38)
                numch=numch+1

        self.tel.curseur(False)
        self.tel.efface()
        self.tel.position(1,2)
        
        self.endline = min(len(self.lines), self.LENPAGE)
        for i in range(0,self.endline):
            self.tel.envoyer(self.lines[i])
            self.tel.envoyer("\r\n")
        
        if(self.endline<len(self.lines)):
            self.sb.showSuite()
        else:
            self.sb.showChoix(self.isEnd())

    def isEndPage(self):
        return (len(self.lines)==self.endline)

    def suite(self):
        if(not self.isEndPage()):
            self.tel.curseur(False)
            dec=min(len(self.lines)-self.endline,self.DECINC)
            self.tel.position(1,2)
            self.tel.supprime(nb_ligne=dec)
            
            self.tel.position(1,24-dec+1)
            self.endline=self.endline+dec
            for i in range(self.endline-dec,self.endline):
                self.tel.envoyer(self.lines[i])
                self.tel.envoyer("\r\n")
            if(self.isEndPage()):
                self.sb.showChoix(self.isEnd())
            else:
                self.sb.showSuite()

    def start(self):
        self.tel.efface('vraimenttout')
        self.sb.affiche()
        self.initPage("start")

    def credits(self):
        self.creditsShowed=True
        self.tel.efface()
        self.tel.position(1,3)
        self.tel.taille(2,2)
        self.tel.envoyer("Autheurs")
        self.tel.taille(1,1)
        self.tel.position(1,5)
        for i in range(0,len(self.story["authors"])):
            self.tel.envoyer(self.story["authors"][i])
            self.tel.envoyer("\r\n")


    def executer(self):
        self.start()
        ranges = ["1","12","123","1234","12345","123456"]
        while True:
            try:
                r = self.tel.recevoir_sequence()
                if r.egale(SUITE):
                    self.suite()
                elif r.egale(SOMMAIRE):
                    break
                elif r.egale(ENVOI):
                    if(not self.isEnd() and self.selch>0):
                        self.initPage(self.currentPage['choices'][self.selch-1]["target"])
                        #self.sb.showChoix(self.isEnd())
                        self.selch=0
                    elif(self.creditsShowed):
                        break
                    elif(self.isEnd()):
                        self.credits()

                elif ( not self.isEnd() and chr(r.valeurs[0]) in ranges[len(self.currentPage['choices'])-1]):
                    self.selch=int(chr(r.valeurs[0]))
                    self.sb.changeChoix(self.selch)
                else:
                    print(r.valeurs)

            except Empty :
                pass

class MyMenu(Menu):
    def gere_touche(self, sequence):
        assert isinstance(sequence, Sequence)

        if sequence.egale(RETOUR):
            selection = self.option_precedente(self.selection)
            if selection == None:
                self.minitel.bip()
            else:
                self.change_selection(selection)

            return True

        if sequence.egale(SUITE):
            selection = self.option_suivante(self.selection)
            if selection == None:
                self.minitel.bip()
            else:
                self.change_selection(selection)

            return True

        return False

class Bibli:
    
    def __init__(self, minitel, dirname):

        self.tel=minitel
        self.stories = []
        self.titles = []
        for f in glob.glob(dirname+"/*.json"):
            s = Story(minitel,f)
            self.stories.append(s)
            self.titles.append(s.story['title'])

        self.menu = MyMenu(minitel, self.titles, 1, 8)


    def affiche(self):
        self.tel.curseur(False)
        self.tel.efface('vraimenttout')
        self.tel.position(1,1)
        
        self.tel.envoyer("Les commandes :\r\n")
        self.tel.effet(inversion = True)
        self.tel.envoyer("RETOUR")
        self.tel.effet(inversion = False)
        self.tel.envoyer(" Précedent\r\n")
        self.tel.effet(inversion = True)
        self.tel.envoyer("SUITE")
        self.tel.effet(inversion = False)
        self.tel.envoyer("  Suivant \r\n")
        self.tel.effet(inversion = True)
        self.tel.envoyer("ENVOI")
        self.tel.effet(inversion = False)
        self.tel.envoyer("  Commencer \r\n")
        
        self.tel.position(1,7)
        self.tel.envoyer("Choisissez votre livre:")

        self.menu.affiche()

    def executer(self):
        self.affiche()
        empty=Sequence()
        while True:
            try:
                r = self.tel.recevoir_sequence(attente=10)
                if( not self.menu.gere_touche(r)):
                    if r.egale(ENVOI):
                        self.stories[self.menu.selection].executer()
                        self.affiche()
            except Empty:
                self.tel.position(24,0)
                #self.tel.envoyer("Début")

def executer(minitel):
    #b = Bibli(minitel,"bibli")
    #b.executer()
    s = Story(minitel,"fablab.json")
    s.executer()
