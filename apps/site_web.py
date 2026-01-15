import sys
import json
from cryptography.fernet import Fernet
from time import sleep
from dotenv import load_dotenv
import os
import certifi
import requests


from minitel.Minitel import Empty, Sequence
from minitel.constantes import SOMMAIRE, ENVOI
from minitel.ui.ChampTexte import ChampTexte
from minitel.ui.Menu import Menu
from minitel.ui.Conteneur import Conteneur
from miniui.LogoMASTIC import LogoMASTIC



class SiteWeb():

    def __init__(self, minitel):
        load_dotenv()

        self.minitel=minitel
        self.server=os.getenv("SITE_TOKEN")
        self.f = Fernet(os.getenv("API_KEY"))
        self.emailInput= ChampTexte(minitel, 1,17,38,50)
        self.type = Menu(minitel,["Pro", "Perso"],1, 20)
        self.cont = Conteneur(minitel, 1,11,40,10)
        self.cont.ajoute(self.emailInput)
        self.cont.ajoute(self.type)
        self.logo = LogoMASTIC(minitel)


    def affiche(self):
        self.minitel.efface()
        self.logo.affiche(10,1)
        self.minitel.position(1,11)
        self.minitel.envoyer("Veuillez renseigner votre adresse mail\r\npour recevoir un lien vous permettant\r\nd'écrire un article sur le site du\r\nFablab MASTIC.\r\n\r\nAdresse:")
        self.minitel.position(1,19)
        self.minitel.envoyer("Quel type de projet :")
        self.cont.affiche()
        #self.minitel.echo(True)
    def executer(self):
        empty=Sequence()
        while True:
            try:
                r = self.minitel.recevoir_sequence(attente=10)
                if( not self.cont.gere_touche(r)):
                    if r.egale(SOMMAIRE):
                        return
                    if r.egale(ENVOI):
                        email=self.emailInput.valeur
                        cat="projet"
                        if(self.type.selection == 0):
                            cat='projet'
                        elif(self.type.selection == 1):
                            cat = 'bricolo'
                        print(email)
                        print(cat)
                        email=email.lower()
                        if(email.endswith("@univ")):
                            email = email+"-grenoble-alpes.fr"
                        if(email.endswith("@etu.univ")):
                            email = email+"-grenoble-alpes.fr"

                        infos = {"email":email, "cat":cat}

                        enc_infos = self.f.encrypt(json.dumps(infos).encode('utf-8'))
                        ret = requests.post(self.server,verify=False,
                                            data={'infos':enc_infos} )
                        if(ret.status_code == 200):
                            print('All good')
                            self.minitel.position(1,24)
                            self.minitel.envoyer("Mail envoyé")
                            sleep(3)
                            self.minitel.efface('ligne')
                            self.emailInput.reinitialise()
                            self.emailInput.affiche()
                            self.cont.active(0)
                        else:
                            print('fail')
                            self.minitel.position(1,24)
                            self.minitel.envoyer("Erreur: vérifiez les informations")
                            sleep(3)
                            self.minitel.efface('ligne')
                            self.cont.active(0)

            except Empty:
                pass

def executer(minitel):
    site = SiteWeb(minitel)
    site.affiche()
    site.executer()
