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
from miniui.LogoMASTIC import LogoMASTIC

class MailInfos():

    def __init__(self, minitel):
        load_dotenv()
        self.minitel=minitel
        self.server=os.getenv("SITE_INFOS")
        self.f = Fernet(os.getenv("API_KEY"))
        self.emailInput= ChampTexte(minitel, 1,16,38,50)
        self.logo = LogoMASTIC(minitel)


    def affiche(self):
        self.minitel.efface()
        self.logo.affiche(10,1)
        self.minitel.position(1,11)
        self.minitel.envoyer("Veuillez renseigner votre adresse mail\r\npour recevoir les informations du\r\nFablab MASTIC.\r\n\r\nAdresse:")
        self.emailInput.affiche()
    def executer(self):
        empty=Sequence()
        while True:
            try:
                r = self.minitel.recevoir_sequence(attente=10)
                if( not self.emailInput.gere_touche(r)):
                    if r.egale(SOMMAIRE):
                        return
                    if r.egale(ENVOI):
                        email=self.emailInput.valeur
                        cat="projet"
                        print(email)
                        email=email.lower()
                        if(email.endswith("@univ")):
                            email = email+"-grenoble-alpes.fr"
                        if(email.endswith("@etu.univ")):
                            email = email+"-grenoble-alpes.fr"

                        infos = {"email":email}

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
                        else:
                            print('fail')
                            self.minitel.position(1,24)
                            self.minitel.envoyer("Erreur: vérifiez les informations")
                            sleep(3)
                            self.minitel.efface('ligne')
                            self.emailInput.affiche()

            except Empty:
                pass

def executer(minitel):
    site = MailInfos(minitel)
    site.affiche()
    site.executer()
