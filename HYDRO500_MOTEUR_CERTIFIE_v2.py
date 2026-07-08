#!/usr/bin/env python3
"""
================================================================================
HYDRO500 — MÉTA-PROMPT EXÉCUTABLE EN 30 ÉTAPES
POUR LE SYSTÈME RAG-MCP-AGENTS IA DE CLAUDE CODE
================================================================================

NATURE DE CE FICHIER
--------------------
Ce fichier est simultanément :
  (a) un MÉTA-PROMPT : chaque étape est une fonction dont le docstring est la
      directive d'agent (MISSION / MÉTHODE / CONTRÔLES / REFUS) ;
  (b) un MOTEUR EXÉCUTABLE : le corps de chaque étape exécute réellement le
      calcul — l'agent qui lit ce fichier et l'exécute ABOUTIT AU TARIF.

Exécution autonome :   python3 HYDRO500_METAPROMPT_30_ETAPES.py
Dépendances :          bibliothèque standard Python uniquement.

DIRECTIVES PERMANENTES POUR LES AGENTS (à charger dans le contexte système)
---------------------------------------------------------------------------
D1. LANGUE : tous les livrables en français, registre institutionnel expert.
D2. EF-01 (ANTI-STUB) : ne JAMAIS fabriquer d'interface API. L'interface MCP
    ci-dessous est un point d'intégration NEUTRE : par défaut, exécution
    locale pure ; l'agent lie ses vrais outils via enregistrer_outil().
    Inspecter les fichiers réels avant toute exécution.
D3. TARIF = SORTIE : aucune valeur de tarif, de TPC, d'IDC ou de covenant ne
    doit être saisie à la main. Les valeurs de référence de l'étape 30 sont
    des contrôles de NON-RÉGRESSION, jamais des cibles à forcer.
D4. REFUS DE CERTIFIER : si un encadrement de dichotomie est invalide, si un
    point fixe ne converge pas, si emplois ≠ ressources, ou si le pacte
    actionnaires est incohérent, l'agent lève RefusCertification et STOPPE.
    Il ne « répare » jamais silencieusement.
D5. TRAÇABILITÉ : chaque exécution écrit le registre, le rapport, les TSV
    mensuels (P1) et annuels (P2). Tout chiffre du rapport provient d'une
    variable du moteur.
D6. RAG : l'index local ci-dessous (IndexRAG) est remplaçable par le store
    RAG du système ; les documents à indexer en priorité sont :
    registre_parametres.txt, rapport_certification.txt, et ce fichier.
D7. CLASSIFICATION : CONFIDENTIEL — Diffusion réservée à l'État.
================================================================================
"""
import os
from functools import cache
from itertools import pairwise
from typing import Any


#==================================================================================================
# NOYAU CERTIFIÉ : params.py
#==================================================================================================
"""
HYDRO500 — REGISTRE DES PARAMÈTRES (INPUT)
===========================================================================
Chaque paramètre est déclaré avec : nom, valeur, unité, source, statut.
Statuts :
  INPUT       = donnée d'entrée officielle fournie par l'État
  CONVENTION  = convention de modélisation explicite (documentée, ajustable)
  CALCULÉ     = dérivé d'autres paramètres (jamais saisi à la main)
Le tarif n'apparaît PAS ici : c'est une SORTIE du moteur.
===========================================================================
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Param:
    code: str
    valeur: object
    unite: str
    source: str
    statut: str
    note: str = ""


def registre() -> list:
    """Construit le registre unique des parametres, conventions et sorties calculees."""
    P: list[Param] = []
    A = P.append

    # ---- 1. MACRO (3) ----------------------------------------------------
    A(Param("MACRO.INFLATION_CM",      0.02,   "%/an",  "Cadrage État",          "INPUT"))
    A(Param("MACRO.INFLATION_EUR",     0.02,   "%/an",  "Cadrage État",          "INPUT"))
    A(Param("MACRO.FX_EUR_XAF",        656.0,  "XAF/EUR","Parité fixe CEMAC",    "INPUT"))

    # ---- 2. TIMING (8) ---------------------------------------------------
    A(Param("TIME.TRAVAUX_DEBUT",      "2025-09", "date", "Planning État",       "INPUT",
            "Travaux préparatoires (early works)"))
    A(Param("TIME.TRAVAUX_DUREE",      15,     "mois",  "Planning État",         "INPUT"))
    A(Param("TIME.CONST_DEBUT",        "2027-01", "date","Planning État",        "INPUT"))
    A(Param("TIME.CONST_DUREE",        67,     "mois",  "Planning État",         "INPUT",
            "01/2027 -> 07/2032 inclus"))
    A(Param("TIME.FC",                 "2027-05-31", "date", "Planning État",    "INPUT",
            "Mois 5 de la construction"))
    A(Param("TIME.COD",                "2032-07-31", "date", "Planning État",    "INPUT",
            "Mois 67 de la construction"))
    A(Param("TIME.PPA_DUREE",          35,     "ans",   "Contrat PPA",           "INPUT"))
    A(Param("TIME.P0_DEBUT",           "2023-01", "date","Historique projet",    "CONVENTION",
            "Début des dépenses de développement (DEVEX)"))

    # ---- 3. TECHNIQUE (6) ------------------------------------------------
    A(Param("TECH.CAPACITE_MW",        500.0,  "MW",    "Fiche technique",       "INPUT"))
    A(Param("TECH.PRODUCTION_GWH",     3300.0, "GWh/an","Fiche technique",       "INPUT"))
    A(Param("TECH.INDISPONIBILITE",    0.10,   "-",     "Fiche technique",       "INPUT"))
    A(Param("TECH.DISPONIBILITE",      0.90,   "-",     "= 1 - indisponibilité", "CALCULÉ"))
    A(Param("TECH.MW_DISPONIBLES",     450.0,  "MW",    "= 500 x 0,90",          "CALCULÉ"))
    A(Param("TECH.FACTEUR_CHARGE",     0.753,  "-",     "= 3300/(500x8760/1000)", "CALCULÉ",
            "Arrondi a 3 decimales ; controle recalcule avec tolerance 5e-3"))

    # ---- 4. REVENUS (7) — les 3 tarifs année 1 sont des SORTIES ----------
    A(Param("REV.IDX_OM",              0.02,   "%/an",  "Contrat PPA",           "INPUT"))
    A(Param("REV.IDX_WATER",           0.02,   "%/an",  "Contrat PPA",           "INPUT"))
    A(Param("REV.IDX_CAPACITY",        0.01,   "%/an",  "Contrat PPA",           "INPUT"))
    A(Param("REV.OM_CHARGE_A1",        None,   "EUR/kW/mois", "SORTIE moteur",   "CALCULÉ",
            "Pass-through OPEX O&M + E&S"))
    A(Param("REV.WATER_CHARGE_A1",     None,   "EUR/kW/mois", "SORTIE moteur",   "CALCULÉ",
            "Pass-through redevance d'eau"))
    A(Param("REV.CAPACITY_CHARGE_A1",  None,   "EUR/kW/mois", "SORTIE moteur",   "CALCULÉ",
            "INCONNUE PRINCIPALE - résolue par dichotomie"))
    A(Param("REV.BASE_FACTURATION",    450.0,  "MW",    "= MW disponibles",      "CALCULÉ"))

    # ---- 5. COÛTS DE PROJET (13) ------------------------------------------
    A(Param("COST.DEVEX_BASE",         73.0,   "MEUR",  "Budget État",           "INPUT"))
    A(Param("COST.DEVEX_CONTING",      0.10,   "-",     "Budget État",           "INPUT"))
    A(Param("COST.CAPEX_BASE",         1215.0, "MEUR",  "Budget État",           "INPUT",
            "Contient DÉJÀ les 6 CAPEX spécifiques ci-dessous (traçage, pas d'addition)"))
    A(Param("COST.CAPEX_CONTING",      0.18,   "-",     "Budget État",           "INPUT"))
    A(Param("COST.CAPEX_CITE",         29.0,   "MEUR",  "Budget État",           "INPUT", "Inclus dans CAPEX_BASE"))
    A(Param("COST.CAPEX_COMBUSTIBLES", 60.0,   "MEUR",  "Budget État",           "INPUT", "Inclus dans CAPEX_BASE"))
    A(Param("COST.CAPEX_CIMENT",       20.0,   "MEUR",  "Budget État",           "INPUT", "Inclus dans CAPEX_BASE"))
    A(Param("COST.CAPEX_FER",          10.0,   "MEUR",  "Budget État",           "INPUT", "Inclus dans CAPEX_BASE"))
    A(Param("COST.CAPEX_NUTRITION",    10.0,   "MEUR",  "Budget État",           "INPUT", "Inclus dans CAPEX_BASE"))
    A(Param("COST.CAPEX_MAISONS",      10.0,   "MEUR",  "Budget État",           "INPUT",
            "145 maisons - inclus dans CAPEX_BASE"))
    A(Param("COST.CAPEX_ANTICIPES",    11.0,   "MEUR",  "Budget État",           "INPUT",
            "Décaissés pendant les travaux préparatoires Sep/2025->Nov/2026"))
    A(Param("COST.ASSURANCE",          16.0,   "MEUR",  "Budget État",           "INPUT"))
    A(Param("COST.SUCCESS_FEE",        15.0,   "MEUR",  "Budget État",           "INPUT", "Payé au FC"))

    # ---- 6. COÛTS D'EXPLOITATION (3) --------------------------------------
    A(Param("OPEX.OM",                 28.1,   "kEUR/MW/an", "Budget État",      "INPUT"))
    A(Param("OPEX.ES",                 3.0,    "kEUR/MW/an", "Budget État",      "INPUT"))
    A(Param("OPEX.REDEVANCE_EAU",      24.4,   "kEUR/MW/an", "Budget État",      "INPUT"))

    # ---- 7. BFR (2) --------------------------------------------------------
    A(Param("BFR.CLIENTS_JOURS",       60,     "jours", "Convention bancaire",   "INPUT"))
    A(Param("BFR.FOURNISSEURS_JOURS",  60,     "jours", "Convention bancaire",   "INPUT"))

    # ---- 8. COMPTABILITÉ (1) -----------------------------------------------
    A(Param("COMPTA.DEPRECIATION",     35,     "ans",   "Normes comptables",     "INPUT"))

    # ---- 9. FISCALITÉ (18) --------------------------------------------------
    A(Param("TAX.TVA_TAUX",            0.195,  "-",     "CGI Cameroun",          "INPUT",
            "Paramétrable : 0,1925 ou 0,195"))
    A(Param("TAX.TVA_DELAI_REMB",      24,     "mois",  "CGI Cameroun",          "INPUT"))
    A(Param("TAX.IS_TAUX",             0.33,   "-",     "CGI Cameroun",          "INPUT"))
    A(Param("TAX.IS_EXO_A1_5",         0.75,   "-",     "Convention État",       "INPUT"))
    A(Param("TAX.IS_EXO_A1_5_FIN_AN",  5,      "annee", "Convention État",       "INPUT",
            "Derniere annee de la premiere tranche d'exoneration IS"))
    A(Param("TAX.IS_EXO_A6_10",        0.50,   "-",     "Convention État",       "INPUT"))
    A(Param("TAX.IS_EXO_A6_10_FIN_AN", 10,     "annee", "Convention État",       "INPUT",
            "Derniere annee de la seconde tranche d'exoneration IS"))
    A(Param("TAX.RAS_EQUITY",          0.15,   "-",     "CGI Cameroun",          "INPUT"))
    A(Param("TAX.RAS_EQ_EXO_A1_5",     0.50,   "-",     "Convention État",       "INPUT"))
    A(Param("TAX.RAS_EQ_EXO_A1_5_FIN_AN", 5,   "annee", "Convention État",       "INPUT",
            "Derniere annee de la premiere tranche d'exoneration RAS equity"))
    A(Param("TAX.RAS_EQ_EXO_A6_10",    0.25,   "-",     "Convention État",       "INPUT"))
    A(Param("TAX.RAS_EQ_EXO_A6_10_FIN_AN", 10, "annee", "Convention État",       "INPUT",
            "Derniere annee de la seconde tranche d'exoneration RAS equity"))
    A(Param("TAX.RAS_DETTE",           0.00,   "-",     "CGI Cameroun",          "INPUT",
            "S'applique aussi aux intérêts SHL"))
    A(Param("TAX.DEPRECIATION_FISC",   35,     "ans",   "CGI Cameroun",          "INPUT"))
    A(Param("TAX.THINCAP_RATIO",       1.5,    "x FP",  "CGI Cameroun",          "INPUT"))
    A(Param("TAX.THINCAP_EBITDA",      0.25,   "x EBITDA", "CGI Cameroun",       "INPUT",
            "Plafond de déductibilité des intérêts liés"))
    A(Param("TAX.DEFICIT_REPORT_ACTIVE", False, "-", "Arbitrage fiscal a confirmer", "INPUT",
            "False par defaut : neutralite numerique de la version certifiee"))
    A(Param("TAX.DEFICIT_REPORT_DUREE", 0, "ans", "Arbitrage fiscal a confirmer", "INPUT",
            "Duree utilisee seulement si TAX.DEFICIT_REPORT_ACTIVE=True"))

    # ---- 10. FINANCEMENT — COVENANTS (3) ------------------------------------
    A(Param("FIN.MAX_GEARING",         0.75,   "-",     "Term sheet",            "INPUT"))
    A(Param("FIN.MIN_DSCR",            1.40,   "x",     "Term sheet",            "INPUT"))
    A(Param("FIN.DSRA_MOIS",           6,      "mois",  "Term sheet",            "INPUT"))

    # ---- 11. DETTE INTERNATIONALE (6) ----------------------------------------
    A(Param("DI.MATURITE",             20,     "ans",   "Term sheet",            "INPUT",
            "Courant depuis le FC"))
    A(Param("DI.UPFRONT",              0.0150, "-",     "Term sheet",            "INPUT"))
    A(Param("DI.COMMITMENT",           0.0135, "-/an",  "Term sheet",            "INPUT"))
    A(Param("DI.IFC_ARRANGER",         0.0050, "-",     "Term sheet",            "INPUT"))
    A(Param("DI.SWAP",                 0.0300, "-/an",  "Term sheet",            "INPUT"))
    A(Param("DI.MARGE",                0.0475, "-/an",  "Term sheet",            "INPUT"))

    # ---- 12. DETTE LOCALE (8) --------------------------------------------------
    A(Param("DL.TENOR",                21,     "ans",   "Term sheet",            "INPUT",
            "Courant depuis le FC"))
    A(Param("DL.UPFRONT",              0.0150, "-",     "Term sheet",            "INPUT"))
    A(Param("DL.COMMITMENT",           0.0150, "-/an",  "Term sheet",            "INPUT"))
    A(Param("DL.TAUX_FIXE",            0.0800, "-/an",  "Term sheet",            "INPUT"))
    A(Param("DL.BM_UPFRONT",           0.0090, "-",     "Garantie Banque Mondiale", "INPUT"))
    A(Param("DL.BM_COMMITMENT",        0.0025, "-/an",  "Garantie Banque Mondiale", "INPUT"))
    A(Param("DL.BM_MARGE",             0.0080, "-/an",  "Garantie Banque Mondiale", "INPUT"))
    A(Param("DL.VOLUME_GARANTI",       200.0,  "MEUR",  "Garantie Banque Mondiale", "INPUT",
            "Plafond de la tranche locale"))

    # ---- 13. EQUITY (16) ----------------------------------------------------------
    A(Param("EQ.PART_A",               0.50,   "-",     "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.PART_B",               0.50,   "-",     "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.FP_PART_EQUITY",       0.40,   "-",     "Pacte actionnaires",    "INPUT",
            "FP = 40% de l'equity (=10% du TPC)"))
    A(Param("EQ.SHL_PART_EQUITY",      0.60,   "-",     "Pacte actionnaires",    "INPUT",
            "SHL = 60% de l'equity (=15% du TPC)"))
    A(Param("EQ.FP_A",                 0.20,   "de l'equity totale", "Pacte",   "INPUT",
            "= 50 % de la poche FP (40 %) — A détient 20 %+30 % = 50 % de l'equity"))
    A(Param("EQ.FP_B",                 0.20,   "de l'equity totale", "Pacte",   "INPUT",
            "= 50 % de la poche FP (40 %)"))
    A(Param("EQ.SHL_A",                0.30,   "de l'equity totale", "Pacte",   "INPUT",
            "= 50 % de la poche SHL (60 %)"))
    A(Param("EQ.SHL_B",                0.30,   "de l'equity totale", "Pacte",   "INPUT",
            "= 50 % de la poche SHL (60 %)"))
    A(Param("EQ.TRI_CIBLE_A",          0.16,   "-/an",  "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.TRI_CIBLE_B",          0.16,   "-/an",  "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.SHL_DEV_TAUX_A",       0.0875, "-/an",  "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.SHL_DEV_TAUX_B",       0.0875, "-/an",  "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.SHL_CONST_TAUX_A",     0.12,   "-/an",  "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.SHL_CONST_TAUX_B",     0.12,   "-/an",  "Pacte actionnaires",    "INPUT"))
    A(Param("EQ.MIGA_PREMIUM",         0.0130, "-/an",  "Police MIGA",           "INPUT",
            "Sur fonds propres investis"))
    A(Param("EQ.MIGA_COMMITMENT",      0.0100, "-/an",  "Police MIGA",           "INPUT",
            "Sur fonds propres engagés non tirés"))

    # ---- CONVENTIONS DE MODÉLISATION (36, explicites, ajustables) ----------------
    A(Param("CONV.SCURVE",             (0.10, 0.20, 0.24, 0.22, 0.16, 0.08),
            "-", "Courbe en S standard EPC", "CONVENTION",
            "6 tranches cumulées sur 67 mois, interpolation linéaire mensuelle"))
    A(Param("CONV.PROFIL_DEVEX",       "uniforme_P0_debut_FC_inclus", "-", "Convention de modélisation",
            "CONVENTION", "DEVEX réparti uniformément de TIME.P0_DEBUT au mois de TIME.FC inclus"))
    A(Param("CONV.TVA_CAS",            "A+B",  "-",     "Exigence État",         "CONVENTION",
            "Le moteur exécute SYSTÉMATIQUEMENT les deux cas (A = hors base ; B = financée)"))
    A(Param("CONV.EQUITY_FIRST",       True,   "-",     "Pratique bancaire",     "CONVENTION",
            "Equity injectée avant tirages de dette"))
    A(Param("CONV.BORNE_TARIF_MIN",    5.0,    "EUR/kW/mois", "Encadrement solveur", "CONVENTION"))
    A(Param("CONV.BORNE_TARIF_MAX",    300.0,  "EUR/kW/mois", "Encadrement solveur", "CONVENTION"))
    A(Param("CONV.EPS_TARIF",          1e-7,   "EUR/kW/mois", "Tolérance dichotomie", "CONVENTION"))
    A(Param("CONV.EPS_TPC",            1e-6,   "MEUR",  "Tolérance point fixe",  "CONVENTION"))
    A(Param("CONV.FLUX_OPS_TIMING",    "fin d'année", "-", "Actualisation",      "CONVENTION",
            "Flux opérationnels actualisés en fin d'année (prudent)"))
    A(Param("CONV.DSCR_CONVENTION",    "DUAL_PRE_IS_REFERENCE_AND_POST_TAX_COVENANT",
            "-", "Convention bancaire", "CONVENTION",
            "Tableau de passage : Convention A pré-IS calculée ; covenant prudent post-IS conservé et testé"))
    A(Param("CONV.DSCR_TIMING",        "annuel_fin_exercice", "-", "Convention bancaire", "CONVENTION",
            "DSCR calculé sur des agrégats annuels, cohérent avec les flux P2 en fin d'année"))
    A(Param("CONV.DAY_COUNT_BFR",       365.0,  "jours/an", "Convention de modélisation", "CONVENTION",
            "Base jours utilisée pour clients/fournisseurs du BFR"))
    A(Param("CONV.KW_PAR_MW",           1000.0, "kW/MW", "Convention d'unité", "CONVENTION"))
    A(Param("CONV.MWH_PAR_GWH",         1000.0, "MWh/GWh", "Convention d'unité", "CONVENTION"))
    A(Param("CONV.KWH_PAR_MWH",         1000.0, "kWh/MWh", "Convention d'unité", "CONVENTION"))
    A(Param("CONV.EUR_PAR_MEUR",        1e6,    "EUR/MEUR", "Convention d'unité", "CONVENTION"))
    A(Param("CONV.MOIS_FC_CONSTRUCTION", 5,     "mois", "Planning État", "CONVENTION",
            "Financial Close au mois 5 de la construction, donc dette inexistante avant ce mois"))
    A(Param("CONV.HEURES_PAR_AN",       8760.0, "h/an", "Convention d'unité", "CONVENTION"))
    A(Param("CONV.MOIS_PAR_AN",         12.0,   "mois/an", "Convention de calendrier", "CONVENTION"))
    A(Param("CONV.PASSTHROUGH_INDEXATION", "contrat_IDX_vs_couts_inflation_CM", "-",
            "Convention de modélisation", "CONVENTION",
            "Le pass-through est exact en annee 1 ; l'ecart d'indexation est un risque de base documente"))
    A(Param("CONV.MIGA_PRIME_TIMING", "prorata_mensuel_non_compose", "-",
            "Convention MIGA", "CONVENTION",
            "Prime annuelle repartie proportionnellement par mois ; somme annuelle conservee"))
    A(Param("CONV.TRI_BORNE_MIN",      1e-4,   "-/an", "Encadrement TRI", "CONVENTION"))
    A(Param("CONV.TRI_BORNE_MAX",      0.60,   "-/an", "Encadrement TRI", "CONVENTION"))
    A(Param("CONV.TRI_EPS_NPV",        1e-9,   "MEUR", "Tolerance TRI NPV", "CONVENTION"))
    A(Param("CONV.TRI_EPS_TAUX",       1e-9,   "-/an", "Tolerance TRI taux", "CONVENTION"))
    A(Param("CONV.TRI_MAX_ITER",       200,    "iterations", "Encadrement TRI", "CONVENTION"))
    A(Param("CONV.DICHO_TARIF_MAX_ITER", 120,  "iterations", "Solveur tarif", "CONVENTION"))
    A(Param("CONV.PF_TPC_MAX_ITER",    60,     "iterations", "Point fixe TPC", "CONVENTION"))
    A(Param("CONV.DSRA_MAX_ITER",      60,     "iterations", "Sous-point-fixe DSRA", "CONVENTION"))
    A(Param("CONV.DSRA_EPS",           1e-9,   "MEUR", "Sous-point-fixe DSRA", "CONVENTION"))
    A(Param("CONV.ACTUALISATION_MILIEU_MOIS", 0.5, "mois", "Actualisation", "CONVENTION"))
    A(Param("CONV.SIGNE_FLUX_ROUND_DECIMALES", 10, "decimales", "Controle TRI", "CONVENTION"))
    A(Param("CONV.EMPLOIS_RESSOURCES_TOL", 0.01, "MEUR", "Controle E=R", "CONVENTION"))
    A(Param("CONV.SCENARIO_TVA_B1950", 0.1950, "-", "Scenario aveugle", "CONVENTION"))
    A(Param("CONV.SCENARIO_TVA_B1925", 0.1925, "-", "Scenario aveugle", "CONVENTION"))

    return P


def afficher_registre(P, fichier=None):
    """Rend le registre sous forme texte et l'ecrit eventuellement dans un fichier."""
    lignes = []
    lignes.append("=" * 110)
    lignes.append(f"REGISTRE DES PARAMÈTRES — {len(P)} paramètres déclarés")
    lignes.append("=" * 110)
    lignes.append(f"{'CODE':<26}{'VALEUR':>18}  {'UNITÉ':<14}{'STATUT':<12}{'SOURCE':<26}NOTE")
    lignes.append("-" * 110)
    for p in P:
        v = p.valeur
        if isinstance(v, float):
            # notation scientifique sous 1e-3 : jamais tronqué en 0
            vs = f"{v:.1e}" if v != 0.0 and abs(v) < 1e-3 else f"{v:,.4f}".rstrip("0").rstrip(".")
        elif v is None:
            vs = "— (sortie)"
        else:
            vs = str(v)
        lignes.append(f"{p.code:<26}{vs:>18}  {p.unite:<14}{p.statut:<12}{p.source:<26}{p.note}")
    lignes.append("-" * 110)
    n_in = sum(1 for p in P if p.statut == "INPUT")
    n_cv = sum(1 for p in P if p.statut == "CONVENTION")
    n_ca = sum(1 for p in P if p.statut == "CALCULÉ")
    lignes.append(f"TOTAL : {len(P)} paramètres  |  INPUT : {n_in}  |  CONVENTION : {n_cv}  |  CALCULÉ : {n_ca}")
    texte = "\n".join(lignes)
    print(texte)
    if fichier:
        with open(fichier, "w", encoding="utf-8") as f:
            f.write(texte + "\n")
    return texte


def as_dict(P):
    """Convertit le registre Param en dictionnaire code -> valeur pour le moteur."""
    return {p.code: p.valeur for p in P}


#==================================================================================================
# NOYAU CERTIFIÉ : construction.py
#==================================================================================================
"""
HYDRO500 — MODULE CONSTRUCTION (PHASE P0 + P1), PAS MENSUEL
============================================================================
Responsabilités :
  1. Échéancier mensuel des dépenses (P0 : DEVEX + early works ; P1 : CAPEX
     par courbe en S, assurance, success fee).
  2. Financement mensuel : equity d'abord (convention documentée), puis
     tirages de dette (locale plafonnée au volume garanti, solde en dette
     internationale).
  3. IDC RÉELS : intérêts mensuels composés sur encours tirés, capitalisés.
  4. Frais exacts : upfront (au FC, sur facilités engagées), commitment
     (mensuel, sur non-tiré), IFC arranger, Banque Mondiale.
  5. TVA : Cas A (hors base) / Cas B (financée, remboursée à 24 mois,
     impact IDC et dette intégralement recalculé).
  6. DSRA au COD (6 mois de service de dette), financée par dette,
     résolue par sous-point-fixe (la DSRA dépend du DS qui dépend du solde
     qui inclut la DSRA).
  7. POINT FIXE GLOBAL sur le TPC : TPC = Σ(emplois) avec
     Equity = 25% TPC et Facilités = 75% TPC.
Sorties : structure ConstructionResult, totalement traçable, lignes
mensuelles exportables en CSV.
============================================================================
"""

def taux_mensuel(taux_annuel: float, mois_par_an: float = 12.0) -> float:
    """Taux mensuel équivalent (composition exacte)."""
    return (1.0 + taux_annuel) ** (1.0 / mois_par_an) - 1.0


@cache
def ym_tuple(valeur: str) -> tuple:
    """Convertit une date YYYY-MM ou YYYY-MM-DD en tuple (annee, mois)."""
    annee, mois = str(valeur)[:7].split("-")
    return int(annee), int(mois)


@cache
def mois_entre(debut: str, fin: str) -> int:
    """Calcule l'ecart en mois calendaires entre deux dates du registre."""
    annee_debut, mois_debut = ym_tuple(debut)
    annee_fin, mois_fin = ym_tuple(fin)
    return (annee_fin - annee_debut) * 12 + (mois_fin - mois_debut)


def mois_fc_construction(prm) -> int:
    """Retourne le mois de construction correspondant au Financial Close."""
    return mois_entre(prm["TIME.CONST_DEBUT"], prm["TIME.FC"]) + 1


def duree_construction_mois(prm) -> int:
    """Retourne la duree de construction derivee de TIME.CONST_DEBUT et TIME.COD."""
    return mois_entre(prm["TIME.CONST_DEBUT"], prm["TIME.COD"]) + 1


def debut_p1_annees(prm) -> float:
    """Retourne le debut de construction P1 en annees depuis TIME.P0_DEBUT."""
    return mois_entre(prm["TIME.P0_DEBUT"], prm["TIME.CONST_DEBUT"]) / prm["CONV.MOIS_PAR_AN"]


def poids_scurve(n_mois: int, tranches) -> list:
    """Poids mensuels d'une courbe en S en 6 tranches cumulées,
    interpolée linéairement sur n_mois. Somme exactement = 1."""
    cum_bornes = [0.0]
    for t in tranches:
        cum_bornes.append(cum_bornes[-1] + t)
    # cum_bornes = [0, .10, .30, .54, .76, .92, 1.00]
    def cum(x):  # x dans [0, 6]
        k = min(int(x), 5)
        f = x - k
        return cum_bornes[k] + (cum_bornes[k + 1] - cum_bornes[k]) * f
    poids = []
    for m in range(n_mois):
        x0 = 6.0 * m / n_mois
        x1 = 6.0 * (m + 1) / n_mois
        poids.append(cum(x1) - cum(x0))
    # correction résiduelle d'arrondi sur le dernier mois
    poids[-1] += 1.0 - sum(poids)
    return poids


@dataclass
class LigneMensuelle:
    mois: int              # 1..67 (P1) ; P0 dans une table séparée
    libelle: str
    capex: float = 0.0
    assurance: float = 0.0
    success_fee: float = 0.0
    upfront_fees: float = 0.0
    commitment_fees: float = 0.0
    tva_decaisse: float = 0.0
    tva_rembourse: float = 0.0
    dsra: float = 0.0
    tirage_equity: float = 0.0
    tirage_di: float = 0.0
    tirage_dl: float = 0.0
    idc_di: float = 0.0
    idc_dl: float = 0.0
    solde_di: float = 0.0
    solde_dl: float = 0.0
    equity_restante: float = 0.0


@dataclass
class ConstructionResult:
    cas_tva: str
    tpc: float
    equity_totale: float
    facilite_di: float
    facilite_dl: float
    solde_di_cod: float
    solde_dl_cod: float
    idc_total_di: float
    idc_total_dl: float
    upfronts_total: float
    commitments_total: float
    dsra: float
    tva_receivable_cod: float          # TVA décaissée non encore remboursée au COD (Cas B)
    tva_remb_ops: dict = field(default_factory=dict)   # {année_ops: MEUR remboursés}
    couts_directs: float = 0.0
    rollup_p0: float = 0.0             # intérêts SHL dev capitalisés jusqu'au FC
    p0_balance_fc: float = 0.0         # principal + intérêts P0 au FC (crédit equity)
    p0_cash_mensuel: list = field(default_factory=list)  # [(mois_depuis_2023_01, montant)]
    equity_cash_p1: list = field(default_factory=list)   # [(mois_construction, montant)]
    lignes: list = field(default_factory=list)
    iterations_pf: int = 0
    convergence_pf: float = 0.0
    shl_balance_cod: float = 0.0       # SHL (dev roll-up + tirages SHL P1) capitalisé 12% -> COD
    fp_verse_total: float = 0.0
    shl_verse_total: float = 0.0
    detail_tpc: dict = field(default_factory=dict)


def _echeancier_p0(prm) -> tuple:
    """DEVEX (P0) + CAPEX anticipés (early works) : décaissements mensuels
    portés par les actionnaires, capitalisés au taux SHL développement
    jusqu'au FC. Retourne (liste_cash, balance_au_FC, interets_rollup).
    Axe temporel : mois 0 = TIME.P0_DEBUT ; FC pilote par TIME.FC."""
    devex_total = prm["COST.DEVEX_BASE"] * (1.0 + prm["COST.DEVEX_CONTING"])
    anticipes = prm["COST.CAPEX_ANTICIPES"]
    t_shl_dev = taux_mensuel(prm["EQ.SHL_DEV_TAUX_A"], prm["CONV.MOIS_PAR_AN"])
    assert abs(prm["EQ.SHL_DEV_TAUX_A"] - prm["EQ.SHL_DEV_TAUX_B"]) < 1e-12

    mois_fc_p0 = mois_entre(prm["TIME.P0_DEBUT"], prm["TIME.FC"])
    mois_travaux_debut = mois_entre(prm["TIME.P0_DEBUT"], prm["TIME.TRAVAUX_DEBUT"])

    # DEVEX : uniforme de TIME.P0_DEBUT au mois du FC inclus
    n_devex = mois_fc_p0 + 1
    flux = [(m, devex_total / n_devex) for m in range(n_devex)]
    # Early works : a partir de TIME.TRAVAUX_DEBUT pour TIME.TRAVAUX_DUREE mois
    n_ew = int(prm["TIME.TRAVAUX_DUREE"])
    for k in range(n_ew):
        flux.append((mois_travaux_debut + k, anticipes / n_ew))
    flux.sort()

    # Capitalisation au FC
    balance = 0.0
    principal = 0.0
    for (m, montant) in flux:
        n_mois_capital = mois_fc_p0 - m  # du décaissement au FC
        balance += montant * (1.0 + t_shl_dev) ** n_mois_capital
        principal += montant
    rollup = balance - principal
    return flux, balance, rollup, principal


def _simuler_une_passe(prm, tpc_guess: float, cas_tva: str, strict: bool = False,
                       verbose=False) -> ConstructionResult:
    """Une passe complète de simulation mensuelle P1 pour un TPC donné.
    Retourne le résultat ; le point fixe extérieur itère sur tpc_guess.
    strict=False : pendant les itérations du point fixe, un dépassement
    transitoire des facilités est autorisé (le TPC suivant les redimensionne).
    strict=True  : passe de validation finale — tout dépassement = erreur."""
    n = duree_construction_mois(prm)              # 67 mois par defaut
    mois_fc = mois_fc_construction(prm)  # FC = fin mai 2027 = mois 5 par defaut
    poids = poids_scurve(n, prm["CONV.SCURVE"])

    capex_total = prm["COST.CAPEX_BASE"] * (1.0 + prm["COST.CAPEX_CONTING"])
    assurance_total = prm["COST.ASSURANCE"]
    success_fee = prm["COST.SUCCESS_FEE"]

    # P0 (indépendant du TPC)
    p0_flux, p0_balance_fc, rollup_p0, _p0_principal = _echeancier_p0(prm)

    # Equity & facilités pour ce TPC
    equity_totale = (1.0 - prm["FIN.MAX_GEARING"]) * tpc_guess
    dette_totale = prm["FIN.MAX_GEARING"] * tpc_guess
    fac_dl = min(prm["DL.VOLUME_GARANTI"], dette_totale)
    fac_di = dette_totale - fac_dl

    # Taux mensuels
    r_di = taux_mensuel(prm["DI.SWAP"] + prm["DI.MARGE"], prm["CONV.MOIS_PAR_AN"])
    r_dl = taux_mensuel(prm["DL.TAUX_FIXE"] + prm["DL.BM_MARGE"], prm["CONV.MOIS_PAR_AN"])
    cf_di = prm["DI.COMMITMENT"] / prm["CONV.MOIS_PAR_AN"]
    cf_dl = (prm["DL.COMMITMENT"] + prm["DL.BM_COMMITMENT"]) / prm["CONV.MOIS_PAR_AN"]

    tva = prm["TAX.TVA_TAUX"]
    delai_tva = int(prm["TAX.TVA_DELAI_REMB"])

    # État
    solde_di = 0.0
    solde_dl = 0.0
    idc_di = 0.0
    idc_dl = 0.0
    upfronts = 0.0
    commitments = 0.0
    equity_restante = equity_totale - p0_balance_fc   # crédit P0 (principal cash + roll-up non-cash)
    if equity_restante < 0:
        raise RuntimeError("Equity insuffisante pour couvrir le crédit P0 — TPC incohérent")

    lignes = []
    equity_cash_p1 = []
    tva_payee_par_mois = {}      # mois -> TVA décaissée (Cas B)
    tva_remb_ops: dict[int, float] = {}
    tva_receivable = 0.0
    shl_tirages = []             # (mois, montant SHL) pour capitalisation 12 % -> COD

    part_fp = prm["EQ.FP_PART_EQUITY"]
    part_shl = prm["EQ.SHL_PART_EQUITY"]
    r_shl_c = taux_mensuel(prm["EQ.SHL_CONST_TAUX_A"], prm["CONV.MOIS_PAR_AN"])
    assert abs(prm["EQ.SHL_CONST_TAUX_A"] - prm["EQ.SHL_CONST_TAUX_B"]) < 1e-12

    fp_verse = 0.0
    shl_verse = 0.0

    for m in range(1, n + 1):
        L = LigneMensuelle(mois=m, libelle=f"M{m:02d}")

        # ---- 1. Intérêts du mois sur encours tirés (IDC, capitalisés) ----
        if m > mois_fc:
            i_di = solde_di * r_di
            i_dl = solde_dl * r_dl
            solde_di += i_di
            solde_dl += i_dl
            idc_di += i_di
            idc_dl += i_dl
            L.idc_di, L.idc_dl = i_di, i_dl

        # ---- 2. Emplois du mois --------------------------------------------
        L.capex = capex_total * poids[m - 1]
        L.assurance = assurance_total / n
        if m == mois_fc:
            L.success_fee = success_fee
            # Upfront fees au FC sur les facilités ENGAGÉES
            up_di = fac_di * (prm["DI.UPFRONT"] + prm["DI.IFC_ARRANGER"])
            up_dl = fac_dl * (prm["DL.UPFRONT"] + prm["DL.BM_UPFRONT"])
            L.upfront_fees = up_di + up_dl
            upfronts += L.upfront_fees

        # Commitment fees : mensuelles sur le non-tiré, à partir du FC
        if m >= mois_fc:
            nt_di = max(0.0, fac_di - solde_di)
            nt_dl = max(0.0, fac_dl - solde_dl)
            L.commitment_fees = nt_di * cf_di + nt_dl * cf_dl
            commitments += L.commitment_fees

        # TVA (Cas B uniquement) : décaissée sur le CAPEX du mois,
        # remboursée par l'État 24 mois plus tard.
        if cas_tva == "B":
            L.tva_decaisse = tva * L.capex
            tva_payee_par_mois[m] = L.tva_decaisse
            m_remb = m - delai_tva
            if m_remb >= 1 and m_remb in tva_payee_par_mois:
                L.tva_rembourse = tva_payee_par_mois[m_remb]

        # DSRA au COD (mois n) — résolue par sous-point-fixe local
        if m == n:
            # Service annuel post-COD approché sur soldes actuels + DSRA
            # (2 itérations internes suffisent, convergence quadratique)
            dsra = 0.0
            dsra_max_iter = int(prm["CONV.DSRA_MAX_ITER"])
            for _ in range(dsra_max_iter):
                b_di = solde_di + 0.0
                b_dl = solde_dl + 0.0
                # la DSRA est tirée sur les facilités au prorata du headroom
                ht_di = max(0.0, fac_di - b_di)
                ht_dl = max(0.0, fac_dl - b_dl)
                ht = ht_di + ht_dl
                if ht > 1e-9:
                    b_di += dsra * ht_di / ht
                    b_dl += dsra * ht_dl / ht
                ds_an = _service_annuel(prm, b_di, b_dl)
                dsra_new = ds_an * prm["FIN.DSRA_MOIS"] / prm["CONV.MOIS_PAR_AN"]
                if abs(dsra_new - dsra) < prm["CONV.DSRA_EPS"]:
                    dsra = dsra_new
                    break
                dsra = dsra_new
            else:
                raise RuntimeError(
                    f"Sous-point-fixe DSRA non converge en {dsra_max_iter} iterations")
            L.dsra = dsra

        # ---- 3. Besoin de financement du mois -----------------------------
        besoin = (L.capex + L.assurance + L.success_fee + L.upfront_fees +
                  L.commitment_fees + L.tva_decaisse - L.tva_rembourse + L.dsra)

        # ---- 4. Financement : equity d'abord, puis dette -------------------
        if m <= mois_fc:
            # Avant FC : equity uniquement (dette pas encore disponible)
            tirage_eq = besoin
            tirage_dette = 0.0
        else:
            if prm["CONV.EQUITY_FIRST"]:
                tirage_eq = min(besoin, equity_restante)
                tirage_dette = besoin - tirage_eq
            else:
                ht_di = max(0.0, fac_di - solde_di)
                ht_dl = max(0.0, fac_dl - solde_dl)
                dette_possible = ht_di + ht_dl
                tirage_dette = min(besoin, dette_possible)
                tirage_eq = besoin - tirage_dette
        equity_restante -= tirage_eq
        L.tirage_equity = tirage_eq
        if tirage_eq > 1e-12:
            equity_cash_p1.append((m, tirage_eq))
            fp_verse += tirage_eq * part_fp
            shl_verse += tirage_eq * part_shl
            shl_tirages.append((m, tirage_eq * part_shl))

        if tirage_dette > 1e-12:
            # Prorata du headroom disponible (locale plafonnée)
            ht_di = max(0.0, fac_di - solde_di)
            ht_dl = max(0.0, fac_dl - solde_dl)
            ht = ht_di + ht_dl
            if tirage_dette > ht + 1e-6:
                if strict:
                    raise RuntimeError(
                        f"Mois {m} : besoin {tirage_dette:.3f} > headroom {ht:.3f} "
                        "— dépassement de facilité en passe stricte : REFUS")
                # Mode itératif : le dépassement est porté par la tranche
                # internationale (le point fixe redimensionnera les facilités)
                t_di = (tirage_dette * (ht_di / ht) if ht > 0 else tirage_dette)
                t_dl = (tirage_dette - t_di) if ht > 0 else 0.0
                solde_di += t_di
                solde_dl += t_dl
            else:
                t_di = tirage_dette * (ht_di / ht) if ht > 0 else 0.0
                t_dl = tirage_dette - t_di
                solde_di += t_di
                solde_dl += t_dl
            L.tirage_di, L.tirage_dl = t_di, t_dl

        L.solde_di, L.solde_dl = solde_di, solde_dl
        L.equity_restante = equity_restante
        lignes.append(L)

    # TVA non remboursée au COD -> remboursée pendant l'exploitation (Cas B)
    if cas_tva == "B":
        for m, montant in tva_payee_par_mois.items():
            m_remb = m + delai_tva
            if m_remb > n:
                annee_ops = (m_remb - n - 1) // int(prm["CONV.MOIS_PAR_AN"]) + 1
                tva_remb_ops[annee_ops] = tva_remb_ops.get(annee_ops, 0.0) + montant
                tva_receivable += montant

    # SHL au COD : roll-up P0 (converti en SHL au FC, convention documentée)
    # + tirages SHL de P1, capitalisés à 12 % jusqu'au COD.
    shl_cod = p0_balance_fc * part_shl_conversion(prm) * (1.0 + r_shl_c) ** (n - mois_fc)
    for (m, mnt) in shl_tirages:
        shl_cod += mnt * (1.0 + r_shl_c) ** (n - m)

    # FP total versé = part FP des injections cash P1 + part FP du crédit P0
    fp_total = fp_verse + p0_balance_fc * (1.0 - part_shl_conversion(prm))
    shl_total = shl_verse + p0_balance_fc * part_shl_conversion(prm)

    couts_directs = (prm["COST.DEVEX_BASE"] * (1.0 + prm["COST.DEVEX_CONTING"]) +
                     prm["COST.CAPEX_ANTICIPES"] +
                     capex_total + assurance_total + success_fee)

    dsra_val = lignes[-1].dsra
    tpc_emplois = (couts_directs + rollup_p0 + idc_di + idc_dl +
                   upfronts + commitments + dsra_val +
                   (tva_receivable if cas_tva == "B" else 0.0))

    res = ConstructionResult(
        cas_tva=cas_tva, tpc=tpc_emplois, equity_totale=equity_totale,
        facilite_di=fac_di, facilite_dl=fac_dl,
        solde_di_cod=solde_di, solde_dl_cod=solde_dl,
        idc_total_di=idc_di, idc_total_dl=idc_dl,
        upfronts_total=upfronts, commitments_total=commitments,
        dsra=dsra_val, tva_receivable_cod=tva_receivable,
        tva_remb_ops=tva_remb_ops, couts_directs=couts_directs,
        rollup_p0=rollup_p0, p0_balance_fc=p0_balance_fc,
        p0_cash_mensuel=p0_flux, equity_cash_p1=equity_cash_p1,
        lignes=lignes, shl_balance_cod=shl_cod,
        fp_verse_total=fp_total, shl_verse_total=shl_total,
        detail_tpc={
            "Coûts directs": couts_directs,
            "Roll-up SHL dév. (P0)": rollup_p0,
            "IDC dette internationale": idc_di,
            "IDC dette locale": idc_dl,
            "Upfront fees": upfronts,
            "Commitment fees": commitments,
            "DSRA": dsra_val,
            "Créance TVA au COD (Cas B)": tva_receivable if cas_tva == "B" else 0.0,
        })
    return res


def part_shl_conversion(prm) -> float:
    """Convention : le crédit P0 (principal + roll-up) est réparti FP/SHL
    dans les mêmes proportions que l'equity (40/60)."""
    return prm["EQ.SHL_PART_EQUITY"]


def _service_annuel(prm, solde_di: float, solde_dl: float) -> float:
    """Service de dette annuel post-COD (annuités mensuelles constantes,
    maturités courant depuis le FC — donc raccourcies de 62 mois)."""
    mois_an = int(prm["CONV.MOIS_PAR_AN"])
    mois_fc_a_cod = duree_construction_mois(prm) - mois_fc_construction(prm)   # 62 mois par defaut
    n_di = int(prm["DI.MATURITE"]) * mois_an - mois_fc_a_cod   # 178 mensualités
    n_dl = int(prm["DL.TENOR"]) * mois_an - mois_fc_a_cod      # 190 mensualités
    r_di = taux_mensuel(prm["DI.SWAP"] + prm["DI.MARGE"], prm["CONV.MOIS_PAR_AN"])
    r_dl = taux_mensuel(prm["DL.TAUX_FIXE"] + prm["DL.BM_MARGE"], prm["CONV.MOIS_PAR_AN"])
    p_di = solde_di * r_di / (1.0 - (1.0 + r_di) ** (-n_di)) if solde_di > 0 else 0.0
    p_dl = solde_dl * r_dl / (1.0 - (1.0 + r_dl) ** (-n_dl)) if solde_dl > 0 else 0.0
    return prm["CONV.MOIS_PAR_AN"] * (p_di + p_dl)


def point_fixe_construction(prm, cas_tva: str, verbose=True) -> ConstructionResult:
    """POINT FIXE GLOBAL : itère TPC_{k+1} = Emplois(TPC_k) jusqu'à
    convergence < CONV.EPS_TPC. Refuse si non-convergence."""
    eps = prm["CONV.EPS_TPC"]
    # Amorçage : coûts directs (le point fixe fait le reste)
    tpc = (prm["COST.DEVEX_BASE"] * 1.1 + prm["COST.CAPEX_ANTICIPES"] +
           prm["COST.CAPEX_BASE"] * 1.18 + prm["COST.ASSURANCE"] +
           prm["COST.SUCCESS_FEE"])
    historique = []
    pf_max_iter = int(prm["CONV.PF_TPC_MAX_ITER"])
    for k in range(1, pf_max_iter + 1):
        res = _simuler_une_passe(prm, tpc, cas_tva, strict=False)
        delta = res.tpc - tpc
        historique.append((k, tpc, res.tpc, delta))
        if verbose and (k <= 3 or abs(delta) < eps):
            print(f"    PF-TPC it.{k:02d} : {tpc:12.4f} -> {res.tpc:12.4f}  (Δ = {delta:+.6f} MEUR)")
        if abs(delta) < eps:
            # PASSE DE VALIDATION STRICTE au TPC convergé :
            # tout dépassement de facilité y serait une erreur bloquante.
            res_final = _simuler_une_passe(prm, res.tpc, cas_tva, strict=True)
            res_final.iterations_pf = k
            res_final.convergence_pf = abs(res_final.tpc - res.tpc)
            return res_final
        tpc = res.tpc
    raise RuntimeError(
        f"Point fixe TPC non converge en {pf_max_iter} iterations - REFUS DE CERTIFIER")


#==================================================================================================
# NOYAU CERTIFIÉ : exploitation.py
#==================================================================================================
"""
HYDRO500 — MODULE EXPLOITATION (PHASE P2), 35 ANNÉES
============================================================================
Responsabilités :
  1. Tableaux d'amortissement EXACTS des deux dettes (annuités mensuelles,
     maturités courant depuis le FC), agrégés par année d'exploitation :
     intérêts, principal, encours.
  2. Revenus 3 composantes ; O&M et Water charges déterminées par
     pass-through STRICT des coûts (sortie du moteur, pas une entrée).
  3. Fiscalité : amortissement fiscal, escalier IS, sous-capitalisation
     (double test 1,5x FP et 25 % EBITDA), RAS dividendes avec escalier.
  4. BFR : clients 60 j sur revenus, fournisseurs 60 j sur OPEX ;
     libération en fin de PPA.
  5. Cascade : DS -> intérêts SHL (cash) -> sweep principal SHL ->
     dividendes nets de RAS. Intérêts SHL impayés capitalisés.
  6. Covenants : DSCR annuel, LLCR, PLCR, gearing.
============================================================================
"""
from dataclasses import dataclass, field


@dataclass
class AnneeOps:
    annee: int
    rev_capacity: float = 0.0
    rev_om: float = 0.0
    rev_water: float = 0.0
    revenu_total: float = 0.0
    opex: float = 0.0
    ebitda: float = 0.0
    amortissement: float = 0.0
    int_senior: float = 0.0
    principal_senior: float = 0.0
    ds_senior: float = 0.0
    encours_fin: float = 0.0
    int_shl_accru: float = 0.0
    int_shl_deductible: float = 0.0
    base_is: float = 0.0
    taux_is_eff: float = 0.0
    impot_is: float = 0.0
    delta_bfr: float = 0.0
    tva_remb: float = 0.0
    cfads_pre_is: float = 0.0
    cfads_post_is: float = 0.0
    cfads: float = 0.0
    dscr_pre_is: float | None = None
    dscr_post_is: float | None = None
    dscr: float | None = None
    dsra_liberee: float = 0.0
    bfr_libere: float = 0.0
    cash_apres_ds: float = 0.0
    int_shl_paye: float = 0.0
    shl_rembourse: float = 0.0
    solde_shl_fin: float = 0.0
    dividende_brut: float = 0.0
    ras: float = 0.0
    dividende_net: float = 0.0
    flux_actionnaires: float = 0.0


_CACHE_DETTE: dict[int, tuple[object, object]] = {}


def tableaux_dette(prm, constr: ConstructionResult):
    """Cache par objet ConstructionResult : la dette ne depend pas du tarif,
    elle n'est donc calculee qu'une fois par resolution (69 appels -> 1)."""
    entree = _CACHE_DETTE.get(id(constr))
    if entree is not None and entree[0] is constr:
        return entree[1]
    resultat = _tableaux_dette_calc(prm, constr)
    if len(_CACHE_DETTE) > 64:
        _CACHE_DETTE.clear()
    _CACHE_DETTE[id(constr)] = (constr, resultat)
    return resultat


def _tableaux_dette_calc(prm, constr: ConstructionResult):
    """Amortissements mensuels exacts -> agrégation annuelle.
    Retourne dict {annee: (interets, principal, encours_fin)} et n_annees_ds."""
    mois_an = int(prm["CONV.MOIS_PAR_AN"])
    mois_fc_a_cod = duree_construction_mois(prm) - mois_fc_construction(prm)
    plans = []
    for (solde, tenor_ans, taux) in [
        (constr.solde_di_cod, int(prm["DI.MATURITE"]),
         prm["DI.SWAP"] + prm["DI.MARGE"]),
        (constr.solde_dl_cod, int(prm["DL.TENOR"]),
         prm["DL.TAUX_FIXE"] + prm["DL.BM_MARGE"]),
    ]:
        n = tenor_ans * mois_an - mois_fc_a_cod
        r = taux_mensuel(taux, prm["CONV.MOIS_PAR_AN"])
        pmt = solde * r / (1.0 - (1.0 + r) ** (-n)) if solde > 0 else 0.0
        plans.append((solde, r, pmt, n))

    n_max = max(p[3] for p in plans)
    n_annees = (n_max + mois_an - 1) // mois_an
    agreg = {}
    for a in range(1, n_annees + 1):
        agreg[a] = [0.0, 0.0, 0.0]  # intérêts, principal, encours_fin
    for (solde, r, pmt, n) in plans:
        b = solde
        for m in range(1, n + 1):
            a = (m - 1) // mois_an + 1
            i = b * r
            p = pmt - i
            b -= p
            agreg[a][0] += i
            agreg[a][1] += p
        # encours fin d'année pour cette tranche
    # Recalcule encours fin d'année (somme des tranches)
    for a in range(1, n_annees + 1):
        enc = 0.0
        for (solde, r, pmt, n) in plans:
            b = solde
            for _m in range(1, min(n, a * mois_an) + 1):
                i = b * r
                b -= (pmt - i)
            if a * mois_an < n:
                enc += b
            elif (a - 1) * mois_an < n <= a * mois_an:
                enc += max(0.0, b)
        agreg[a][2] = enc
    return agreg, n_annees


def charges_passthrough(prm):
    """O&M charge et Water charge année 1 : pass-through STRICT.
    Ce sont des SORTIES calculées, pas des entrées."""
    kw_par_mw = prm["CONV.KW_PAR_MW"]
    eur_par_meur = prm["CONV.EUR_PAR_MEUR"]
    base_kw_mois = prm["REV.BASE_FACTURATION"] * kw_par_mw * prm["CONV.MOIS_PAR_AN"]
    om_es_an1 = (prm["OPEX.OM"] + prm["OPEX.ES"]) * prm["TECH.CAPACITE_MW"] / kw_par_mw   # MEUR
    eau_an1 = prm["OPEX.REDEVANCE_EAU"] * prm["TECH.CAPACITE_MW"] / kw_par_mw             # MEUR
    r_om = om_es_an1 * eur_par_meur / base_kw_mois     # EUR/kW/mois
    r_water = eau_an1 * eur_par_meur / base_kw_mois    # EUR/kW/mois
    return r_om, r_water


def simuler_exploitation(prm, constr: ConstructionResult, r_capacity: float):
    """Simulation annuelle complète pour une Capacity Charge donnée
    (EUR/kW/mois, année 1). Retourne (liste AnneeOps, flux_actionnaires,
    indicateurs)."""
    n_ans = int(prm["TIME.PPA_DUREE"])
    kw_par_mw = prm["CONV.KW_PAR_MW"]
    eur_par_meur = prm["CONV.EUR_PAR_MEUR"]
    base_kw_mois = prm["REV.BASE_FACTURATION"] * kw_par_mw * prm["CONV.MOIS_PAR_AN"]
    r_om1, r_water1 = charges_passthrough(prm)

    dette, n_ans_ds = tableaux_dette(prm, constr)

    # Amortissement fiscal : base = TPC - DSRA - créance TVA (actifs non amortissables)
    base_amort = constr.tpc - constr.dsra - constr.tva_receivable_cod
    dot_amort = base_amort / prm["TAX.DEPRECIATION_FISC"]

    opex_an1 = ((prm["OPEX.OM"] + prm["OPEX.ES"] + prm["OPEX.REDEVANCE_EAU"]) *
                prm["TECH.CAPACITE_MW"] / kw_par_mw)

    solde_shl = constr.shl_balance_cod
    r_shl = prm["EQ.SHL_CONST_TAUX_A"]
    fp_total = constr.fp_verse_total

    bfr_prec = 0.0
    deficit_reportable: list[tuple[float, int]] = []
    annees = []
    flux_act = []   # (annee, montant) flux nets vers actionnaires (A+B)

    for a in range(1, n_ans + 1):
        L = AnneeOps(annee=a)
        idx = a - 1
        L.rev_capacity = r_capacity * (1 + prm["REV.IDX_CAPACITY"]) ** idx * base_kw_mois / eur_par_meur
        L.rev_om = r_om1 * (1 + prm["REV.IDX_OM"]) ** idx * base_kw_mois / eur_par_meur
        L.rev_water = r_water1 * (1 + prm["REV.IDX_WATER"]) ** idx * base_kw_mois / eur_par_meur
        L.revenu_total = L.rev_capacity + L.rev_om + L.rev_water
        L.opex = opex_an1 * (1 + prm["MACRO.INFLATION_CM"]) ** idx
        L.ebitda = L.revenu_total - L.opex

        # Dette senior
        if a in dette:
            L.int_senior, L.principal_senior, L.encours_fin = dette[a]
            L.ds_senior = L.int_senior + L.principal_senior
        # Amortissement fiscal (35 ans)
        L.amortissement = dot_amort if a <= prm["TAX.DEPRECIATION_FISC"] else 0.0

        # SHL : intérêts accrus sur solde d'ouverture
        L.int_shl_accru = solde_shl * r_shl

        # Sous-capitalisation — double test :
        #   (i) ratio SHL/FP <= 1,5 : si dépassé, intérêts sur l'excédent non déductibles
        #   (ii) intérêts liés déductibles <= 25 % EBITDA
        ratio = solde_shl / fp_total if fp_total > 0 else 0.0
        part_deductible_ratio = min(1.0, prm["TAX.THINCAP_RATIO"] / ratio) if ratio > prm["TAX.THINCAP_RATIO"] else 1.0
        plafond_ebitda = prm["TAX.THINCAP_EBITDA"] * max(0.0, L.ebitda)
        L.int_shl_deductible = min(L.int_shl_accru * part_deductible_ratio, plafond_ebitda)

        # IS
        base_is_avant_report = L.ebitda - L.amortissement - L.int_senior - L.int_shl_deductible
        if prm.get("TAX.DEFICIT_REPORT_ACTIVE", False):
            solde_reports = []
            for restant, age in deficit_reportable:
                if base_is_avant_report > 0.0 and restant > 0.0:
                    utilisation = min(restant, base_is_avant_report)
                    restant -= utilisation
                    base_is_avant_report -= utilisation
                if restant > 1e-12 and age + 1 < int(prm["TAX.DEFICIT_REPORT_DUREE"]):
                    solde_reports.append((restant, age + 1))
            deficit_reportable = solde_reports
            if base_is_avant_report < 0.0 and int(prm["TAX.DEFICIT_REPORT_DUREE"]) > 0:
                deficit_reportable.append((-base_is_avant_report, 0))
        L.base_is = base_is_avant_report
        if a <= prm["TAX.IS_EXO_A1_5_FIN_AN"]:
            exo = prm["TAX.IS_EXO_A1_5"]
        elif a <= prm["TAX.IS_EXO_A6_10_FIN_AN"]:
            exo = prm["TAX.IS_EXO_A6_10"]
        else:
            exo = 0.0
        L.taux_is_eff = prm["TAX.IS_TAUX"] * (1.0 - exo)
        L.impot_is = max(0.0, L.base_is * L.taux_is_eff)

        # BFR
        bfr = (L.revenu_total * prm["BFR.CLIENTS_JOURS"] / prm["CONV.DAY_COUNT_BFR"] -
               L.opex * prm["BFR.FOURNISSEURS_JOURS"] / prm["CONV.DAY_COUNT_BFR"])
        L.delta_bfr = bfr - bfr_prec
        bfr_prec = bfr

        # TVA remboursée pendant l'exploitation (Cas B)
        L.tva_remb = constr.tva_remb_ops.get(a, 0.0)

        # CFADS et DSCR : tableau de passage Convention A pré-IS -> covenant post-IS
        L.cfads_pre_is = L.ebitda - L.delta_bfr + L.tva_remb
        L.cfads_post_is = L.cfads_pre_is - L.impot_is
        L.cfads = L.cfads_post_is
        if L.ds_senior > 1e-9:
            L.dscr_pre_is = L.cfads_pre_is / L.ds_senior
            L.dscr_post_is = L.cfads_post_is / L.ds_senior
            L.dscr = L.dscr_post_is

        # Libérations
        if a == n_ans_ds:
            L.dsra_liberee = constr.dsra
        if a == n_ans:
            L.bfr_libere = bfr  # récupération du BFR en fin de PPA

        # Cascade actionnaires
        cash = L.cfads - L.ds_senior + L.dsra_liberee + L.bfr_libere
        L.cash_apres_ds = cash
        cash = max(0.0, cash)  # pas de distribution négative ; déficit -> capitalisation SHL

        # 1) Intérêts SHL (RAS dette = 0 %)
        L.int_shl_paye = min(cash, L.int_shl_accru)
        cash -= L.int_shl_paye
        impaye = L.int_shl_accru - L.int_shl_paye
        solde_shl += impaye  # capitalisation des intérêts impayés

        # 2) Sweep principal SHL
        L.shl_rembourse = min(cash, solde_shl)
        solde_shl -= L.shl_rembourse
        cash -= L.shl_rembourse
        L.solde_shl_fin = solde_shl

        # 3) Dividendes nets de RAS
        L.dividende_brut = cash
        if a <= prm["TAX.RAS_EQ_EXO_A1_5_FIN_AN"]:
            exo_ras = prm["TAX.RAS_EQ_EXO_A1_5"]
        elif a <= prm["TAX.RAS_EQ_EXO_A6_10_FIN_AN"]:
            exo_ras = prm["TAX.RAS_EQ_EXO_A6_10"]
        else:
            exo_ras = 0.0
        taux_ras = prm["TAX.RAS_EQUITY"] * (1.0 - exo_ras)
        L.ras = L.dividende_brut * taux_ras
        L.dividende_net = L.dividende_brut - L.ras

        # RAS dette sur intérêts SHL (0 % par hypothèse d'entrée)
        int_shl_net = L.int_shl_paye * (1.0 - prm["TAX.RAS_DETTE"])

        L.flux_actionnaires = int_shl_net + L.shl_rembourse + L.dividende_net
        flux_act.append((a, L.flux_actionnaires))
        annees.append(L)

    return annees, flux_act


def covenants(prm, constr, annees):
    """DSCR min, LLCR, PLCR, gearing — tous calculés."""
    if prm["CONV.DSCR_TIMING"] != "annuel_fin_exercice":
        raise RuntimeError(f"Convention DSCR_TIMING non prise en charge: {prm['CONV.DSCR_TIMING']}")
    dscr_list = [(L.annee, L.dscr) for L in annees if L.dscr is not None]
    dscr_pre_is_list = [(L.annee, L.dscr_pre_is) for L in annees if L.dscr_pre_is is not None]
    dscr_post_is_list = [(L.annee, L.dscr_post_is) for L in annees if L.dscr_post_is is not None]
    dscr_min = min(dscr_list, key=lambda x: x[1]) if dscr_list else (None, None)
    dscr_pre_is_min = min(dscr_pre_is_list, key=lambda x: x[1]) if dscr_pre_is_list else (None, None)
    dscr_post_is_min = min(dscr_post_is_list, key=lambda x: x[1]) if dscr_post_is_list else (None, None)

    # Taux d'actualisation pour LLCR/PLCR : coût moyen pondéré de la dette
    d_tot = constr.solde_di_cod + constr.solde_dl_cod
    r_blend = ((constr.solde_di_cod * (prm["DI.SWAP"] + prm["DI.MARGE"]) +
                constr.solde_dl_cod * (prm["DL.TAUX_FIXE"] + prm["DL.BM_MARGE"])) / d_tot)

    n_ds = max(a for a, d in [(L.annee, L.dscr) for L in annees if L.dscr is not None])
    pv_llcr = sum(L.cfads / (1 + r_blend) ** L.annee for L in annees if L.annee <= n_ds)
    pv_plcr = sum(L.cfads / (1 + r_blend) ** L.annee for L in annees)
    llcr = (pv_llcr + constr.dsra) / d_tot
    plcr = (pv_plcr + constr.dsra) / d_tot
    gearing = d_tot / constr.tpc
    return {
        "dscr_min": dscr_min,
        "dscr_pre_is_min": dscr_pre_is_min,
        "dscr_post_is_min": dscr_post_is_min,
        "dscr_convention": prm["CONV.DSCR_CONVENTION"],
        "llcr": llcr, "plcr": plcr,
        "gearing": gearing, "taux_blend": r_blend, "n_annees_ds": n_ds,
    }


#==================================================================================================
# NOYAU CERTIFIÉ : solveur.py
#==================================================================================================
"""
HYDRO500 — FLUX ACTIONNAIRES, TRI A/B, SOLVEUR SÉCURISÉ
============================================================================
  1. Assemblage de la chronique complète des flux actionnaires
     (2023 -> fin de PPA) : sorties P0 (DEVEX, early works), injections
     cash P1, primes MIGA ; entrées : intérêts SHL, principal SHL,
     dividendes nets.
  2. NPV/TRI par actionnaire (A et B calculés SÉPARÉMENT).
  3. Solveur : dichotomie SÉCURISÉE sur la Capacity Charge.
     - Contrainte d'égalité : NPV(16 %) = 0.
     - Contrainte plancher : DSCR min >= 1,40 (si mordante, elle prime).
     - REFUS DE CERTIFIER si l'encadrement [a,b] n'est pas valide.
============================================================================
"""


def t_p0(prm, mois_index):        # mois 0 = TIME.P0_DEBUT, flux en milieu de mois
    """Retourne le temps actuariel des flux P0 en annees depuis janvier 2023."""
    return (mois_index + prm["CONV.ACTUALISATION_MILIEU_MOIS"]) / prm["CONV.MOIS_PAR_AN"]


def t_p1(prm, mois_construction):  # mois 1 = TIME.CONST_DEBUT
    """Retourne le temps actuariel des flux de construction P1."""
    return (
        debut_p1_annees(prm)
        + (mois_construction - prm["CONV.ACTUALISATION_MILIEU_MOIS"]) / prm["CONV.MOIS_PAR_AN"]
    )


def t_cod(prm):
    """Retourne le temps actuariel du COD."""
    return debut_p1_annees(prm) + duree_construction_mois(prm) / prm["CONV.MOIS_PAR_AN"]


def t_ops(prm, annee):        # convention : flux en fin d'année (prudent)
    """Retourne le temps actuariel d'une annee d'exploitation."""
    timing = str(prm["CONV.FLUX_OPS_TIMING"]).strip().lower()
    if timing in ("fin d'année", "fin d'annee", "annuel_fin_exercice"):
        offset = float(annee)
    elif timing in ("milieu d'année", "milieu d'annee", "mid-year", "mid_year"):
        offset = float(annee) - prm["CONV.ACTUALISATION_MILIEU_MOIS"]
    else:
        raise RuntimeError(f"Convention FLUX_OPS_TIMING inconnue: {prm['CONV.FLUX_OPS_TIMING']}")
    return t_cod(prm) + offset


def flux_actionnaires_complets(prm, constr: ConstructionResult, flux_ops):
    """Chronique (t, montant) des flux TOTAUX actionnaires (A+B).
    Négatif = décaissement actionnaires ; positif = encaissement."""
    flux = []
    # P0 : DEVEX + early works (cash réel décaissé par A+B)
    for (m, montant) in constr.p0_cash_mensuel:
        flux.append((t_p0(prm, m), -montant))
    # P1 : injections cash (FP + SHL)
    for (m, montant) in constr.equity_cash_p1:
        flux.append((t_p1(prm, m), -montant))
    # MIGA : commitment (1,00 %) sur FP engagé non tiré pendant P1,
    #        premium (1,30 %) sur FP investi pendant P1 et toute la PPA.
    fp_total = constr.fp_verse_total
    n_c = duree_construction_mois(prm)
    fp_tire = 0.0
    tirages_fp = {m: montant * prm["EQ.FP_PART_EQUITY"]
                  for (m, montant) in constr.equity_cash_p1}
    for m in range(1, n_c + 1):
        fp_tire += tirages_fp.get(m, 0.0)
        prime = (fp_tire * prm["EQ.MIGA_PREMIUM"] +
                 max(0.0, fp_total - fp_tire) * prm["EQ.MIGA_COMMITMENT"]) / prm["CONV.MOIS_PAR_AN"]
        flux.append((t_p1(prm, m), -prime))
    for a in range(1, int(prm["TIME.PPA_DUREE"]) + 1):
        flux.append((t_ops(prm, a), -fp_total * prm["EQ.MIGA_PREMIUM"]))
    # P2 : distributions
    for (a, montant) in flux_ops:
        flux.append((t_ops(prm, a), montant))
    flux.sort()
    return flux


def changements_signe_flux(flux, eps=1e-9, round_decimales=10):
    """Compte les changements de signe après agrégation des flux par date."""
    agreges = {}
    for t, cf in flux:
        cle = round(float(t), int(round_decimales))
        agreges[cle] = agreges.get(cle, 0.0) + cf
    valeurs = [cf for _t, cf in sorted(agreges.items()) if abs(cf) > eps]
    return sum(1 for avant, apres in pairwise(valeurs) if avant * apres < 0.0)


def npv(flux, taux):
    """Calcule la valeur actuelle nette d'une chronique de flux dates."""
    return sum(cf / (1.0 + taux) ** t for (t, cf) in flux)


def tri(flux, lo=1e-4, hi=0.60, eps=1e-9, eps_taux=1e-9,
        max_iter=200, round_decimales=10):
    """TRI par dichotomie sécurisée. Refuse les flux non conventionnels."""
    if changements_signe_flux(flux, eps, round_decimales) > 1:
        raise RefusCertification(
            "TRI potentiellement non unique : flux non conventionnels avec plusieurs changements de signe.")
    f_lo, f_hi = npv(flux, lo), npv(flux, hi)
    if f_lo * f_hi > 0:
        raise RefusCertification("TRI non encadre : NPV(lo) et NPV(hi) ont le meme signe")
    for _ in range(int(max_iter)):
        mid = 0.5 * (lo + hi)
        f_mid = npv(flux, mid)
        if abs(f_mid) < eps or (hi - lo) < eps_taux:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    raise RefusCertification(f"TRI non converge en {int(max_iter)} iterations")


def exiger_tri(flux, libelle: str, prm=None):
    """Calcule un TRI et refuse explicitement si l'encadrement est invalide."""
    if prm is None:
        valeur = tri(flux)
    else:
        valeur = tri(
            flux,
            lo=prm["CONV.TRI_BORNE_MIN"],
            hi=prm["CONV.TRI_BORNE_MAX"],
            eps=prm["CONV.TRI_EPS_NPV"],
            eps_taux=prm["CONV.TRI_EPS_TAUX"],
            max_iter=prm["CONV.TRI_MAX_ITER"],
            round_decimales=prm["CONV.SIGNE_FLUX_ROUND_DECIMALES"],
        )
    if valeur is None:
        raise RefusCertification(f"TRI non encadre pour {libelle}")
    return valeur


class RefusCertification(Exception):
    pass


def _phi_npv(prm, constr, r_cap):
    """Φ(r_cap) = NPV actionnaires @ TRI cible. Croissante en r_cap."""
    annees, flux_ops = simuler_exploitation(prm, constr, r_cap)
    flux = flux_actionnaires_complets(prm, constr, flux_ops)
    cible = prm["EQ.TRI_CIBLE_A"]
    assert abs(prm["EQ.TRI_CIBLE_A"] - prm["EQ.TRI_CIBLE_B"]) < 1e-12
    return npv(flux, cible), annees, flux


def _dscr_min(prm, constr, r_cap):
    """Calcule le DSCR minimum pour une capacity charge donnee."""
    annees, _ = simuler_exploitation(prm, constr, r_cap)
    vals = [L.dscr for L in annees if L.dscr is not None]
    return min(vals)


def resoudre_tarif(prm, constr: ConstructionResult, journal: list):
    """Double résolution sécurisée :
       (1) r_TRI : NPV(16 %) = 0          [contrainte d'égalité]
       (2) r_DSCR : DSCR_min = 1,40       [contrainte plancher]
       Tarif certifié = max(r_TRI, r_DSCR) ; la contrainte mordante est
       identifiée. REFUS si encadrement invalide."""
    a = prm["CONV.BORNE_TARIF_MIN"]
    b = prm["CONV.BORNE_TARIF_MAX"]
    eps = prm["CONV.EPS_TARIF"]
    max_iter = int(prm["CONV.DICHO_TARIF_MAX_ITER"])

    # ---------- (1) Contrainte TRI ----------
    phi_a, _, _ = _phi_npv(prm, constr, a)
    phi_b, _, _ = _phi_npv(prm, constr, b)
    journal.append(f"  Encadrement TRI : Φ({a:.2f}) = {phi_a:+.3f} MEUR ; "
                   f"Φ({b:.2f}) = {phi_b:+.3f} MEUR")
    if phi_a * phi_b > 0:
        raise RefusCertification(
            "ENCADREMENT INVALIDE pour la contrainte TRI : Φ(a) et Φ(b) de même signe.\n"
            f"  Φ({a}) = {phi_a:+.3f} MEUR ; Φ({b}) = {phi_b:+.3f} MEUR.\n"
            "  Le moteur REFUSE DE CERTIFIER un tarif. Vérifier les bornes ou les intrants.")

    lo, hi, f_lo = a, b, phi_a
    it_tri = 0
    while hi - lo > eps:
        it_tri += 1
        mid = 0.5 * (lo + hi)
        f_mid, _, _ = _phi_npv(prm, constr, mid)
        if it_tri <= 3 or it_tri % 8 == 0:
            journal.append(f"    dicho-TRI it.{it_tri:02d} : r = {mid:10.6f}  Φ = {f_mid:+12.6f} MEUR")
        if f_lo * f_mid <= 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid
        if it_tri > max_iter:
            raise RefusCertification(
                f"Dichotomie TRI : non-convergence en {max_iter} iterations.")
    r_tri = 0.5 * (lo + hi)
    journal.append(f"  -> r_TRI = {r_tri:.6f} EUR/kW/mois  ({it_tri} itérations)")

    # ---------- (2) Contrainte DSCR ----------
    d_a = _dscr_min(prm, constr, a)
    d_b = _dscr_min(prm, constr, b)
    cible_dscr = prm["FIN.MIN_DSCR"]
    journal.append(f"  Encadrement DSCR : min-DSCR({a:.2f}) = {d_a:.4f} ; "
                   f"min-DSCR({b:.2f}) = {d_b:.4f} ; plancher = {cible_dscr:.2f}")
    if (d_a - cible_dscr) * (d_b - cible_dscr) > 0:
        if d_a >= cible_dscr:
            r_dscr = a       # plancher jamais mordant sur tout l'intervalle
            journal.append("  -> DSCR >= plancher sur tout l'encadrement : contrainte inactive.")
        else:
            raise RefusCertification(
                "DSCR < plancher sur tout l'encadrement : projet non bancable. REFUS.")
    else:
        lo, hi = a, b
        it_d = 0
        while hi - lo > eps:
            it_d += 1
            mid = 0.5 * (lo + hi)
            if _dscr_min(prm, constr, mid) < cible_dscr:
                lo = mid
            else:
                hi = mid
            if it_d > max_iter:
                raise RefusCertification("Dichotomie DSCR : non-convergence.")
        r_dscr = hi
        journal.append(f"  -> r_DSCR = {r_dscr:.6f} EUR/kW/mois  ({it_d} itérations)")

    # ---------- Arbitrage ----------
    if r_dscr > r_tri + eps:
        r_final, contrainte = r_dscr, "DSCR (plancher bancaire mordant)"
    else:
        r_final, contrainte = r_tri, "TRI actionnaires (égalité)"
    journal.append(f"  CONTRAINTE MORDANTE : {contrainte}")
    return r_final, r_tri, r_dscr, contrainte


#==================================================================================================
# NOYAU CERTIFIÉ : main.py
#==================================================================================================
"""
HYDRO500 — MOTEUR SOUVERAIN DE CALCUL DU TARIF — ORCHESTRATEUR
============================================================================
Exécute : Cas A (TVA hors base) et Cas B (TVA construction financée).
Le tarif est une SORTIE. Aucun résultat affiché n'est codé en dur :
chaque valeur du rapport provient d'une variable calculée par le moteur.
Si l'encadrement du solveur est invalide -> REFUS DE CERTIFIER explicite.
============================================================================
"""
import csv
import io


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hydro500_moteur_souverain")
os.makedirs(OUT, exist_ok=True)


def export_construction_csv(constr, chemin):
    """Exporte la simulation mensuelle de construction dans un TSV auditable."""
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["mois", "capex", "assurance", "success_fee", "upfront_fees",
                    "commitment_fees", "tva_decaisse", "tva_rembourse", "dsra",
                    "tirage_equity", "tirage_dette_intl", "tirage_dette_locale",
                    "idc_intl", "idc_locale", "solde_intl", "solde_locale",
                    "equity_restante"])
        for L in constr.lignes:
            w.writerow([L.mois] + [f"{x:.6f}" for x in [
                L.capex, L.assurance, L.success_fee, L.upfront_fees,
                L.commitment_fees, L.tva_decaisse, L.tva_rembourse, L.dsra,
                L.tirage_equity, L.tirage_di, L.tirage_dl,
                L.idc_di, L.idc_dl, L.solde_di, L.solde_dl, L.equity_restante]])


def export_ops_csv(annees, chemin):
    """Exporte la simulation annuelle d'exploitation dans un TSV auditable."""
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["annee", "rev_capacity", "rev_om", "rev_water", "revenu_total",
                    "opex", "ebitda", "amortissement", "int_senior",
                    "principal_senior", "ds_senior", "encours_fin",
                    "int_shl_accru", "int_shl_deductible", "base_is",
                    "taux_is_eff", "impot_is", "delta_bfr", "tva_remb",
                    "cfads_pre_is", "cfads_post_is", "cfads", "dscr_pre_is",
                    "dscr_post_is", "dscr", "dsra_liberee", "bfr_libere", "int_shl_paye",
                    "shl_rembourse", "solde_shl_fin", "dividende_brut", "ras",
                    "dividende_net", "flux_actionnaires"])
        for L in annees:
            w.writerow([L.annee] + [
                f"{x:.6f}" if isinstance(x, float) else ("" if x is None else x)
                for x in [L.rev_capacity, L.rev_om, L.rev_water, L.revenu_total,
                          L.opex, L.ebitda, L.amortissement, L.int_senior,
                          L.principal_senior, L.ds_senior, L.encours_fin,
                          L.int_shl_accru, L.int_shl_deductible, L.base_is,
                          L.taux_is_eff, L.impot_is, L.delta_bfr, L.tva_remb,
                          L.cfads_pre_is, L.cfads_post_is, L.cfads,
                          L.dscr_pre_is, L.dscr_post_is, L.dscr,
                          L.dsra_liberee, L.bfr_libere,
                          L.int_shl_paye, L.shl_rembourse, L.solde_shl_fin,
                          L.dividende_brut, L.ras, L.dividende_net,
                          L.flux_actionnaires]])


def verifier_coherence_equity(prm, rapport):
    """Contrôle de cohérence du pacte actionnaires (exécuté, pas déclaratif)."""
    R = rapport.append
    R("")
    R("=== CONTRÔLE DE COHÉRENCE DU PACTE ACTIONNAIRES ===")
    c1 = abs(prm["EQ.FP_A"] + prm["EQ.FP_B"] - prm["EQ.FP_PART_EQUITY"]) < 1e-12
    c2 = abs(prm["EQ.SHL_A"] + prm["EQ.SHL_B"] - prm["EQ.SHL_PART_EQUITY"]) < 1e-12
    c3 = abs(prm["EQ.PART_A"] + prm["EQ.PART_B"] - 1.0) < 1e-12
    part_a_equity = prm["EQ.FP_A"] + prm["EQ.SHL_A"]
    part_b_equity = prm["EQ.FP_B"] + prm["EQ.SHL_B"]
    c4 = abs(part_a_equity - prm["EQ.PART_A"] *
             (prm["EQ.FP_PART_EQUITY"] + prm["EQ.SHL_PART_EQUITY"])) < 1e-12
    R(f"  FP_A + FP_B = {prm['EQ.FP_A'] + prm['EQ.FP_B']:.2f} "
      f"vs poche FP {prm['EQ.FP_PART_EQUITY']:.2f}      [{'PASS' if c1 else 'FAIL'}]")
    R(f"  SHL_A + SHL_B = {prm['EQ.SHL_A'] + prm['EQ.SHL_B']:.2f} "
      f"vs poche SHL {prm['EQ.SHL_PART_EQUITY']:.2f}    [{'PASS' if c2 else 'FAIL'}]")
    R(f"  PART_A + PART_B = {prm['EQ.PART_A'] + prm['EQ.PART_B']:.2f}                  "
      f"[{'PASS' if c3 else 'FAIL'}]")
    R(f"  Quote-part equity A = {part_a_equity:.2f} ; B = {part_b_equity:.2f} "
      f"(chacun 50 % de l'equity totale)  [{'PASS' if c4 else 'FAIL'}]")
    if not (c1 and c2 and c3 and c4):
        raise RefusCertification("Pacte actionnaires incohérent — REFUS DE CERTIFIER")


def executer_cas(prm, cas: str, rapport: list, etiquette: str | None = None):
    """Execute un scenario TVA complet et ajoute ses traces au rapport."""
    R = rapport.append
    etiquette = etiquette or cas
    R("")
    R("#" * 100)
    R(f"###   CAS {etiquette} — " +
      ("TVA HORS BASE DE FINANCEMENT (pas de bridge TVA)" if cas == "A"
       else f"TVA CONSTRUCTION FINANCÉE À {prm['TAX.TVA_TAUX']*100:.2f} % "
            f"(remboursement à {int(prm['TAX.TVA_DELAI_REMB'])} mois, IDC et dette recalculés)"))
    R("#" * 100)

    # ============ PHASE 1 : POINT FIXE CONSTRUCTION ============
    R("")
    R("=== ÉTAPE C1 : POINT FIXE TPC (simulation mensuelle P1 complète) ===")
    print(f"\n[Cas {etiquette}] Point fixe TPC en cours...")
    constr = point_fixe_construction(prm, cas)
    R(f"  Convergence : {constr.iterations_pf} itérations, résidu = {constr.convergence_pf:.2e} MEUR")
    R(f"  TPC = {constr.tpc:.4f} MEUR")
    # Clarification pré-FC : qui finance quoi, exécuté depuis les lignes
    mois_fc = mois_fc_construction(prm)
    eq_pre_fc = sum(L.tirage_equity for L in constr.lignes if L.mois <= mois_fc)
    dette_pre_fc = sum(L.tirage_di + L.tirage_dl for L in constr.lignes if L.mois <= mois_fc)
    R(f"  PRÉ-FC (mois 1-{mois_fc}, jan-mai 2027) : equity = {eq_pre_fc:.4f} MEUR ; "
      f"dette = {dette_pre_fc:.4f} MEUR (la dette n'existe qu'à partir du FC)")
    R("")
    R("  Décomposition du TPC (emplois) :")
    total_check = 0.0
    for k, v in constr.detail_tpc.items():
        R(f"    {k:<38} {v:12.4f} MEUR")
        total_check += v
    R(f"    {'TOTAL EMPLOIS':<38} {total_check:12.4f} MEUR")
    R("")
    R("  Ressources :")
    R(f"    {'Equity (25 % TPC)':<38} {constr.equity_totale:12.4f} MEUR")
    R(f"      dont Fonds Propres versés        {constr.fp_verse_total:12.4f} MEUR")
    R(f"      dont SHL versés (+ roll-up P0)   {constr.shl_verse_total:12.4f} MEUR")
    dette_cod = constr.solde_di_cod + constr.solde_dl_cod
    R(f"    {'Dette tirée au COD':<38} {dette_cod:12.4f} MEUR")
    R(f"      dont internationale              {constr.solde_di_cod:12.4f} MEUR "
      f"(facilité {constr.facilite_di:.4f})")
    R(f"      dont locale                      {constr.solde_dl_cod:12.4f} MEUR "
      f"(facilité {constr.facilite_dl:.4f}, plafond BM {prm['DL.VOLUME_GARANTI']:.0f})")
    ressources = constr.equity_totale + dette_cod
    ecart_er = total_check - ressources
    R(f"    {'TOTAL RESSOURCES':<38} {ressources:12.4f} MEUR")
    R(f"  CONTRÔLE EMPLOIS - RESSOURCES = {ecart_er:+.6f} MEUR "
      f"({'PASS' if abs(ecart_er) < prm['CONV.EMPLOIS_RESSOURCES_TOL'] else 'FAIL'})")
    R(f"  IDC total = {constr.idc_total_di + constr.idc_total_dl:.4f} MEUR "
      f"(intl {constr.idc_total_di:.4f} / locale {constr.idc_total_dl:.4f})")
    R(f"  DSRA au COD = {constr.dsra:.4f} MEUR ({prm['FIN.DSRA_MOIS']} mois de service)")
    if cas == "B":
        R(f"  Créance TVA au COD = {constr.tva_receivable_cod:.4f} MEUR ; "
          f"remboursements en exploitation : "
          + ", ".join(f"an {a} : {v:.2f}" for a, v in sorted(constr.tva_remb_ops.items())))
    R(f"  SHL au COD (capitalisé 12 %) = {constr.shl_balance_cod:.4f} MEUR")

    # ============ PHASE 2 : PASS-THROUGH ============
    r_om1, r_water1 = charges_passthrough(prm)
    R("")
    R("=== ÉTAPE C2 : CHARGES PASS-THROUGH (sorties calculées) ===")
    R(f"  O&M Charge année 1   = {r_om1:.6f} EUR/kW/mois (indexée {prm['REV.IDX_OM']*100:.0f} %)")
    R(f"  Water Charge année 1 = {r_water1:.6f} EUR/kW/mois (indexée {prm['REV.IDX_WATER']*100:.0f} %)")

    # ============ PHASE 3 : SOLVEUR SÉCURISÉ ============
    R("")
    R("=== ÉTAPE C3 : RÉSOLUTION DU TARIF (dichotomie sécurisée) ===")
    print(f"[Cas {etiquette}] Résolution du tarif...")
    journal: list[str] = []
    try:
        r_cap, r_tri, r_dscr, contrainte = resoudre_tarif(prm, constr, journal)
    except RefusCertification as e:
        for lg in journal:
            R(lg)
        R("")
        R("  *** REFUS DE CERTIFIER ***")
        R("  " + str(e).replace("\n", "\n  "))
        return None
    for lg in journal:
        R(lg)

    # ============ PHASE 4 : ÉTAT FINAL AU TARIF SOLUTION ============
    phi_final, annees, flux = _phi_npv(prm, constr, r_cap)
    cov = covenants(prm, constr, annees)

    tri_total = exiger_tri(flux, f"flux actionnaires totaux {etiquette}", prm)
    # TRI par actionnaire : A et B calculés SÉPARÉMENT sur leurs quotes-parts
    flux_a = [(t, cf * prm["EQ.PART_A"]) for (t, cf) in flux]
    flux_b = [(t, cf * prm["EQ.PART_B"]) for (t, cf) in flux]
    tri_a = exiger_tri(flux_a, f"flux actionnaire A {etiquette}", prm)
    tri_b = exiger_tri(flux_b, f"flux actionnaire B {etiquette}", prm)

    tarif_total = r_cap + r_om1 + r_water1
    # Conversions
    prod_contrat = prm["TECH.PRODUCTION_GWH"]
    rev_an1 = annees[0].revenu_total
    eur_mwh_contrat = (
        rev_an1 * prm["CONV.EUR_PAR_MEUR"] / (prod_contrat * prm["CONV.MWH_PAR_GWH"])
    )
    fcfa_kwh = eur_mwh_contrat / prm["CONV.KWH_PAR_MWH"] * prm["MACRO.FX_EUR_XAF"]
    fcfa_kw_mois = tarif_total * prm["MACRO.FX_EUR_XAF"]

    R("")
    R("=== ÉTAPE C4 : RÉSULTAT — TOUTES VALEURS ISSUES DU MOTEUR ===")
    R(f"  Capacity Charge (année 1)          = {r_cap:12.6f} EUR/kW/mois")
    R(f"  O&M Charge (année 1)               = {r_om1:12.6f} EUR/kW/mois")
    R(f"  Water Charge (année 1)             = {r_water1:12.6f} EUR/kW/mois")
    R(f"  TARIF TOTAL T0 (année 1)           = {tarif_total:12.6f} EUR/kW/mois")
    R("  Équivalents (calculés) :")
    R(f"    - Revenu année 1                 = {rev_an1:12.4f} MEUR")
    R(f"    - EUR/MWh (base contrat {prod_contrat:.0f} GWh) = {eur_mwh_contrat:10.4f}")
    R(f"    - FCFA/kWh                       = {fcfa_kwh:12.4f}")
    R(f"    - FCFA/kW/mois                   = {fcfa_kw_mois:12.2f}")
    R("")
    R(f"  Contrainte mordante                : {contrainte}")
    R(f"  r_TRI (NPV@{prm['EQ.TRI_CIBLE_A']*100:.0f} % = 0)          = {r_tri:12.6f} EUR/kW/mois")
    R(f"  r_DSCR (min DSCR = {prm['FIN.MIN_DSCR']:.2f})        = {r_dscr:12.6f} EUR/kW/mois")
    R(f"  Vérification NPV au tarif certifié = {phi_final:+.6f} MEUR")
    R("")
    R("=== ÉTAPE C5 : COVENANTS ET RENDEMENTS (audités) ===")
    a_min, v_min = cov["dscr_min"]
    R(f"  DSCR minimum       = {v_min:.4f} (année {a_min})   "
      f"[plancher {prm['FIN.MIN_DSCR']:.2f} : "
      f"{'PASS' if v_min >= prm['FIN.MIN_DSCR'] - 1e-9 else 'FAIL'}]")
    R(f"  LLCR               = {cov['llcr']:.4f}")
    R(f"  PLCR               = {cov['plcr']:.4f}")
    R(f"  Gearing            = {cov['gearing']*100:.4f} %   "
      f"[plafond {prm['FIN.MAX_GEARING']*100:.0f} % : "
      f"{'PASS' if cov['gearing'] <= prm['FIN.MAX_GEARING'] + 1e-9 else 'FAIL'}]")
    R(f"  Taux blend dette   = {cov['taux_blend']*100:.4f} %")
    R(f"  Durée du service   = {cov['n_annees_ds']} années d'exploitation")
    R(f"  TRI actionnaires (A+B) = {tri_total*100:.4f} %" if tri_total else "  TRI : n/c")
    R(f"  TRI Actionnaire A      = {tri_a*100:.4f} %  (cible {prm['EQ.TRI_CIBLE_A']*100:.2f} %)")
    R(f"  TRI Actionnaire B      = {tri_b*100:.4f} %  (cible {prm['EQ.TRI_CIBLE_B']*100:.2f} %)")

    # Profil DSCR (premières années + minimum + dernière année de service)
    R("")
    R("  Profil DSCR :")
    for L in annees:
        if L.dscr is not None and (L.annee <= 3 or L.annee == a_min or
                                   L.annee in (10, 11, 15, 16) or
                                   L.annee == cov["n_annees_ds"]):
            R(f"    année {L.annee:>2} : CFADS {L.cfads:9.3f} / DS {L.ds_senior:9.3f}"
              f"  -> DSCR {L.dscr:7.4f}")

    # ============ EXPORTS ============
    suffixe = f"cas_{etiquette.replace('%', '').replace(',', '_').replace(' ', '')}"
    export_construction_csv(constr, f"{OUT}/construction_mensuelle_{suffixe}.tsv")
    export_ops_csv(annees, f"{OUT}/exploitation_annuelle_{suffixe}.tsv")
    R("")
    R(f"  Exports : construction_mensuelle_{suffixe}.tsv | exploitation_annuelle_{suffixe}.tsv")

    return {
        "cas": cas, "constr": constr, "annees": annees,
        "r_cap": r_cap, "r_om": r_om1, "r_water": r_water1,
        "tarif_total": tarif_total, "eur_mwh": eur_mwh_contrat,
        "fcfa_kwh": fcfa_kwh, "contrainte": contrainte,
        "cov": cov, "tri_a": tri_a, "tri_b": tri_b, "phi": phi_final,
        "r_tri": r_tri, "r_dscr": r_dscr,
    }


def main():
    """Execute l'orchestrateur historique avec sortie rapport complete."""
    print("=" * 100)
    print("HYDRO500 — MOTEUR SOUVERAIN DE CALCUL DU TARIF (full-enterprise, zéro valeur figée)")
    print("=" * 100)

    P = registre()
    rapport = []
    rapport.append(afficher_registre(P, f"{OUT}/registre_parametres.txt"))
    prm = as_dict(P)

    verifier_coherence_equity(prm, rapport)

    # Scénarios imposés : Cas A ; Cas B à 19,50 % ; Cas B à 19,25 % (comparatif TVA)
    scenarios = [
        ("A",       "A",        prm["TAX.TVA_TAUX"]),
        ("B",       "B_19.50",  prm["CONV.SCENARIO_TVA_B1950"]),
        ("B",       "B_19.25",  prm["CONV.SCENARIO_TVA_B1925"]),
    ]
    resultats = {}
    for cas, etiquette, taux_tva in scenarios:
        prm_cas = dict(prm)
        prm_cas["CONV.TVA_CAS"] = cas
        prm_cas["TAX.TVA_TAUX"] = taux_tva
        res = executer_cas(prm_cas, cas, rapport, etiquette=etiquette)
        resultats[etiquette] = res

    # ============ SYNTHÈSE COMPARATIVE ============
    rapport.append("")
    rapport.append("#" * 100)
    rapport.append("###   SYNTHÈSE COMPARATIVE CAS A / CAS B (toutes valeurs calculées)")
    rapport.append("#" * 100)
    if all(resultats.get(k) for k in ("A", "B_19.50", "B_19.25")):
        ra, rb, rb2 = resultats["A"], resultats["B_19.50"], resultats["B_19.25"]
        lignes = [
            ("TPC (MEUR)", ra["constr"].tpc, rb["constr"].tpc),
            ("IDC total (MEUR)",
             ra["constr"].idc_total_di + ra["constr"].idc_total_dl,
             rb["constr"].idc_total_di + rb["constr"].idc_total_dl),
            ("DSRA (MEUR)", ra["constr"].dsra, rb["constr"].dsra),
            ("Capacity Charge (EUR/kW/mois)", ra["r_cap"], rb["r_cap"]),
            ("Tarif total T0 (EUR/kW/mois)", ra["tarif_total"], rb["tarif_total"]),
            ("Tarif (EUR/MWh, base contrat)", ra["eur_mwh"], rb["eur_mwh"]),
            ("Tarif (FCFA/kWh)", ra["fcfa_kwh"], rb["fcfa_kwh"]),
            ("DSCR minimum", ra["cov"]["dscr_min"][1], rb["cov"]["dscr_min"][1]),
            ("LLCR", ra["cov"]["llcr"], rb["cov"]["llcr"]),
            ("PLCR", ra["cov"]["plcr"], rb["cov"]["plcr"]),
            ("TRI A (%)", ra["tri_a"] * 100, rb["tri_a"] * 100),
            ("TRI B (%)", ra["tri_b"] * 100, rb["tri_b"] * 100),
        ]
        lignes2 = [(lib, va, vb,
                    {"TPC (MEUR)": rb2["constr"].tpc,
                     "IDC total (MEUR)": rb2["constr"].idc_total_di + rb2["constr"].idc_total_dl,
                     "DSRA (MEUR)": rb2["constr"].dsra,
                     "Capacity Charge (EUR/kW/mois)": rb2["r_cap"],
                     "Tarif total T0 (EUR/kW/mois)": rb2["tarif_total"],
                     "Tarif (EUR/MWh, base contrat)": rb2["eur_mwh"],
                     "Tarif (FCFA/kWh)": rb2["fcfa_kwh"],
                     "DSCR minimum": rb2["cov"]["dscr_min"][1],
                     "LLCR": rb2["cov"]["llcr"],
                     "PLCR": rb2["cov"]["plcr"],
                     "TRI A (%)": rb2["tri_a"] * 100,
                     "TRI B (%)": rb2["tri_b"] * 100}.get(lib))
                   for (lib, va, vb) in lignes]
        rapport.append(f"  {'Indicateur':<34}{'Cas A':>14}{'B (19,50%)':>14}{'B (19,25%)':>14}"
                       f"{'Δ B50-A':>12}{'Δ B25-B50':>12}")
        rapport.append("  " + "-" * 100)
        for (lib, va, vb, vb2) in lignes2:
            rapport.append(f"  {lib:<34}{va:>14.4f}{vb:>14.4f}{vb2:>14.4f}"
                           f"{vb - va:>+12.4f}{vb2 - vb:>+12.4f}")
        rapport.append("")
        rapport.append(f"  Contrainte mordante Cas A        : {ra['contrainte']}")
        rapport.append(f"  Contrainte mordante Cas B 19,50% : {rb['contrainte']}")
        rapport.append(f"  Contrainte mordante Cas B 19,25% : {rb2['contrainte']}")
        rapport.append("")
        rapport.append(f"  COÛT DU PORTAGE TVA (Cas B 19,50% vs Cas A) : "
                       f"{rb['tarif_total'] - ra['tarif_total']:+.4f} EUR/kW/mois de tarif ; "
                       f"{rb['constr'].tpc - ra['constr'].tpc:+.2f} MEUR de TPC")
        rapport.append(f"  EFFET DU TAUX TVA (19,25% vs 19,50%, Cas B) : "
                       f"{rb2['tarif_total'] - rb['tarif_total']:+.4f} EUR/kW/mois de tarif ; "
                       f"{rb2['constr'].tpc - rb['constr'].tpc:+.2f} MEUR de TPC")

    rapport.append("")
    rapport.append("=" * 100)
    rapport.append("VERDICT : le tarif certifié est la SORTIE du moteur sous contraintes")
    rapport.append("(TRI cible en égalité, DSCR en plancher). Aucune valeur cible n'a été imposée.")
    rapport.append("Statut contractuel : PRÉ-FC — suspensif aux conditions documentaires.")
    rapport.append("=" * 100)

    texte = "\n".join(rapport)
    with open(f"{OUT}/rapport_certification.txt", "w", encoding="utf-8") as f:
        f.write(texte + "\n")

    # Console : sortie complète
    print(texte)
    print(f"\nRapport écrit : {OUT}/rapport_certification.txt")




#==================================================================================================
# MÉTA-PROMPT : LES 30 ÉTAPES + ORCHESTRATEUR AGENTS
#==================================================================================================


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hydro500_metaprompt_agents")
os.makedirs(OUT, exist_ok=True)


# ============================================================================
# INFRASTRUCTURE AGENT : RAG LOCAL + INTERFACE MCP NEUTRE (RÈGLE EF-01)
# ============================================================================

class IndexRAG:
    """Index documentaire local minimal (recherche par termes).
    Le système RAG de Claude Code PEUT le remplacer par son propre store
    vectoriel ; l'interface à respecter est : indexer(id, texte) / chercher(q).
    AUCUNE dépendance externe n'est requise pour l'exécution autonome."""

    def __init__(self):
        """Initialise l'index documentaire local en memoire."""
        self.documents = {}

    def indexer(self, doc_id: str, texte: str):
        """Ajoute ou remplace un document dans l'index local."""
        self.documents[doc_id] = texte

    def chercher(self, requete: str, k: int = 5) -> list:
        """Recherche les lignes les plus pertinentes selon un score lexical simple."""
        termes = [t.lower() for t in requete.split() if len(t) > 2]
        scores = []
        for doc_id, texte in self.documents.items():
            for ligne in texte.splitlines():
                s = sum(ligne.lower().count(t) for t in termes)
                if s > 0:
                    scores.append((s, doc_id, ligne.strip()))
        scores.sort(reverse=True)
        return scores[:k]


class InterfaceMCP:
    """Point d'intégration MCP — CONFORME EF-01 : aucune API n'est fabriquée.
    Par défaut : tout appel non lié retourne {'statut': 'LOCAL'} et le moteur
    poursuit en exécution locale pure. L'agent Claude Code lie ses outils
    réels (ex. validation croisée Gemini Vertex, dépôt Git souverain) via
    enregistrer_outil(nom, fonction) AVANT d'appeler executer_metaprompt()."""

    def __init__(self):
        """Initialise le registre d'outils MCP lies par l'agent."""
        self.outils = {}
        self.journal_appels = []

    def enregistrer_outil(self, nom: str, fonction):
        """Enregistre un outil MCP reel sous un nom stable."""
        self.outils[nom] = fonction

    def appeler(self, nom: str, **kwargs):
        """Appelle un outil MCP si disponible, sinon retourne le fallback LOCAL."""
        self.journal_appels.append(nom)
        if nom in self.outils:
            return self.outils[nom](**kwargs)
        return {"statut": "LOCAL",
                "detail": f"outil MCP '{nom}' non lié — exécution locale (EF-01)"}


# ============================================================================
# LES 30 ÉTAPES — chaque docstring EST la directive d'agent
# ============================================================================

def etape_01_charte(ctx):
    """ÉTAPE 01/30 — CHARTE DE MISSION DE L'AGENT.
    MISSION : calculer de façon autonome le tarif T0 du projet HYDRO500 tel
    que (i) TRI actionnaires = cible en ÉGALITÉ, (ii) DSCR >= plancher, à
    partir EXCLUSIVEMENT des paramètres de base du registre.
    MÉTHODE : exécuter les étapes 02 à 30 dans l'ordre ; toute exception
    RefusCertification interrompt la mission avec diagnostic.
    CONTRÔLES : les directives D1..D7 de l'en-tête sont contraignantes."""
    ctx["directives"] = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]
    ctx["journal"].append("É01 charte chargée : "
                          f"{len(ctx['directives'])} directives contraignantes")


def etape_02_rag(ctx):
    """ÉTAPE 02/30 — INITIALISATION RAG.
    MISSION : indexer les sources de vérité pour que les agents puissent
    répondre à toute question d'audit par citation du corpus.
    MÉTHODE : indexer (1) le présent méta-prompt, (2) le registre des
    paramètres généré à l'étape 04 (ré-indexé alors), (3) le rapport final
    (indexé à l'étape 29). CONTRÔLE : une requête-test doit retourner >= 1
    résultat."""
    rag = IndexRAG()
    rag.indexer("metaprompt", __doc__ or "")
    ctx["rag"] = rag
    test = rag.chercher("tarif sortie")
    assert len(test) >= 1, "RAG : requête-test sans résultat"
    ctx["journal"].append(f"É02 RAG initialisé ({len(test)} résultats au test)")


def etape_03_mcp(ctx):
    """ÉTAPE 03/30 — POINT D'INTÉGRATION MCP (EF-01).
    MISSION : offrir aux agents un point de liaison outillé SANS fabriquer
    d'API. MÉTHODE : InterfaceMCP avec fallback local systématique.
    Exemples d'outils que l'agent PEUT lier : 'validation_croisee'
    (ex. Gemini Vertex), 'depot_git', 'notification_etat'.
    CONTRÔLE : un appel non lié doit retourner statut LOCAL sans erreur."""
    mcp = ctx.get("mcp") or InterfaceMCP()
    r = mcp.appeler("validation_croisee", cible="TPC")
    assert isinstance(r, dict)
    assert r.get("statut") in ("LOCAL", "OK", "PASS", "COMPLETE")
    ctx["mcp"] = mcp
    ctx["journal"].append("É03 interface MCP neutre opérationnelle (fallback LOCAL)")


def etape_04_registre(ctx):
    """ÉTAPE 04/30 — REGISTRE DES PARAMÈTRES (INPUT UNIQUE).
    MISSION : déclarer TOUS les paramètres (valeur, unité, source, statut).
    RÈGLE : le tarif n'y figure que comme SORTIE (valeur None).
    CONTRÔLE : >= 129 paramètres ; comptage par statut affiché."""
    P = registre()
    assert len(P) >= 129, f"Registre insuffisant : {len(P)} < 129"
    texte = afficher_registre(P, f"{OUT}/registre_parametres.txt")
    ctx["rag"].indexer("registre", texte)
    ctx["P"] = P
    ctx["prm"] = as_dict(P)
    ctx["journal"].append(f"É04 registre : {len(P)} paramètres déclarés et indexés RAG")


def etape_05_coherence_intrants(ctx):
    """ÉTAPE 05/30 — COHÉRENCE DES INTRANTS (exécutée, pas déclarative).
    CONTRÔLES : (a) pacte actionnaires (FP_A+FP_B=poche FP ; SHL_A+SHL_B=
    poche SHL ; quote-part A = quote-part B = 50 % de l'equity) ;
    (b) 0 < gearing <= 1 ; (c) taux positifs ; (d) sous-capitalisation
    structurelle SHL/FP = 1,5 exactement (limite saturée par construction).
    REFUS si l'un échoue."""
    prm = ctx["prm"]
    rapport_tmp = []
    verifier_coherence_equity(prm, rapport_tmp)
    ctx["journal"].extend("  " + lg for lg in rapport_tmp if "PASS" in lg or "FAIL" in lg)
    assert 0 < prm["FIN.MAX_GEARING"] <= 1
    for k in ("DI.SWAP", "DI.MARGE", "DL.TAUX_FIXE", "EQ.SHL_CONST_TAUX_A"):
        assert prm[k] > 0, f"taux non positif : {k}"
    ratio = prm["EQ.SHL_PART_EQUITY"] / prm["EQ.FP_PART_EQUITY"]
    assert abs(ratio - prm["TAX.THINCAP_RATIO"]) < 1e-12, \
        "SHL/FP != limite de sous-capitalisation"
    ctx["journal"].append(f"É05 intrants cohérents (SHL/FP = {ratio:.2f} = limite saturée)")


def etape_06_ontologie_temps(ctx):
    """ÉTAPE 06/30 — ONTOLOGIE TEMPORELLE.
    DÉFINITIONS : P0 dév. (01/2023 -> FC) ; P1 construction 67 mois
    (01/2027 -> 07/2032), FC au mois 5 (la dette N'EXISTE PAS avant) ;
    P2 exploitation = durée PPA (35 ans) à compter du COD.
    CONTRÔLE : maturités des dettes courant depuis le FC : mensualités
    post-COD = tenor*12 - 62 > 0."""
    prm = ctx["prm"]
    n = duree_construction_mois(prm)
    mois_fc = mois_fc_construction(prm)
    ctx["temps"] = {"n_const": n, "mois_fc": mois_fc, "fc_a_cod": n - mois_fc,
                    "n_ops": int(prm["TIME.PPA_DUREE"])}
    n_di = int(prm["DI.MATURITE"]) * int(prm["CONV.MOIS_PAR_AN"]) - (n - mois_fc)
    n_dl = int(prm["DL.TENOR"]) * int(prm["CONV.MOIS_PAR_AN"]) - (n - mois_fc)
    assert n_di > 0 and n_dl > 0, "maturités incompatibles avec la durée de chantier"
    ctx["journal"].append(
        f"É06 axe temporel : P1={n} mois (FC au mois {mois_fc}) ; "
        f"échéances post-COD : intl {n_di}, locale {n_dl} mensualités")


def etape_07_ontologie_technique(ctx):
    """ÉTAPE 07/30 — ONTOLOGIE TECHNIQUE.
    DÉFINITIONS : base de facturation = capacité x disponibilité (on ne
    facture pas l'indisponibilité) ; facteur de charge contractuel =
    production / (capacité x 8 760 h).
    CONTRÔLE : recalcul des champs CALCULÉ du registre depuis les INPUT."""
    prm = ctx["prm"]
    mw_disp = prm["TECH.CAPACITE_MW"] * (1 - prm["TECH.INDISPONIBILITE"])
    heures_par_an_gwh_mw = prm["CONV.HEURES_PAR_AN"] / prm["CONV.MWH_PAR_GWH"]
    fc = prm["TECH.PRODUCTION_GWH"] / (prm["TECH.CAPACITE_MW"] * heures_par_an_gwh_mw)
    assert abs(mw_disp - prm["TECH.MW_DISPONIBLES"]) < 1e-9
    assert abs(fc - prm["TECH.FACTEUR_CHARGE"]) < 5e-3
    ctx["journal"].append(f"É07 technique : base facturable {mw_disp:.0f} MW ; "
                          f"FC contractuel {fc*100:.1f} % (recalculés, conformes)")


def etape_08_ontologie_couts(ctx):
    """ÉTAPE 08/30 — ONTOLOGIE DES COÛTS DIRECTS.
    RÈGLE ANTI-DOUBLE-COMPTE : les 6 CAPEX spécifiques (cité, combustibles,
    ciment, fer, nutrition, 145 maisons) sont DÉJÀ dans le CAPEX de base :
    on les TRACE, on ne les ADDITIONNE JAMAIS.
    CONTRÔLE : somme des spécifiques <= CAPEX de base ; coûts directs =
    DEVEX(1+cont) + anticipés + CAPEX(1+cont) + assurance + success fee."""
    prm = ctx["prm"]
    specifiques = (prm["COST.CAPEX_CITE"] + prm["COST.CAPEX_COMBUSTIBLES"] +
                   prm["COST.CAPEX_CIMENT"] + prm["COST.CAPEX_FER"] +
                   prm["COST.CAPEX_NUTRITION"] + prm["COST.CAPEX_MAISONS"])
    assert specifiques <= prm["COST.CAPEX_BASE"], "double compte détecté"
    directs = (prm["COST.DEVEX_BASE"] * (1 + prm["COST.DEVEX_CONTING"]) +
               prm["COST.CAPEX_ANTICIPES"] +
               prm["COST.CAPEX_BASE"] * (1 + prm["COST.CAPEX_CONTING"]) +
               prm["COST.ASSURANCE"] + prm["COST.SUCCESS_FEE"])
    ctx["couts_directs"] = directs
    ctx["journal"].append(f"É08 coûts directs = {directs:.4f} MEUR "
                          f"(spécifiques tracés : {specifiques:.0f} MEUR inclus, non additionnés)")


def etape_09_ontologie_financement(ctx):
    """ÉTAPE 09/30 — ONTOLOGIE DU FINANCEMENT.
    STRUCTURE : Dette = gearing x TPC (locale plafonnée au volume garanti BM,
    solde en internationale) ; Equity = (1-gearing) x TPC, répartie
    FP 40 % / SHL 60 %, chaque poche 50/50 entre A et B.
    Taux tout-compris : intl = swap+marge ; locale = fixe+marge BM."""
    prm = ctx["prm"]
    ctx["taux"] = {"di": prm["DI.SWAP"] + prm["DI.MARGE"],
                   "dl": prm["DL.TAUX_FIXE"] + prm["DL.BM_MARGE"]}
    ctx["journal"].append(
        f"É09 financement : gearing {prm['FIN.MAX_GEARING']*100:.0f} % ; "
        f"taux intl {ctx['taux']['di']*100:.2f} %, locale {ctx['taux']['dl']*100:.2f} % ; "
        f"plafond BM {prm['DL.VOLUME_GARANTI']:.0f} MEUR")


def etape_10_ontologie_fiscale(ctx):
    """ÉTAPE 10/30 — ONTOLOGIE FISCALE.
    ESCALIERS : IS 33 % x (1-75 %) ans 1-5, x (1-50 %) ans 6-10, plein
    ensuite ; RAS dividendes 15 % avec exonérations 50 %/25 % ; RAS
    dette/SHL = 0 %. TVA : taux paramétrable, remboursement 24 mois.
    SOUS-CAPITALISATION : intérêts SHL déductibles si SHL<=1,5xFP ET
    <= 25 % EBITDA (le second test est le mordant en pratique)."""
    prm = ctx["prm"]
    annees_test = (
        1,
        prm["TAX.IS_EXO_A1_5_FIN_AN"],
        prm["TAX.IS_EXO_A1_5_FIN_AN"] + 1,
        prm["TAX.IS_EXO_A6_10_FIN_AN"],
        prm["TAX.IS_EXO_A6_10_FIN_AN"] + 1,
    )
    barême = [
        (
            a,
            prm["TAX.IS_TAUX"] * (
                1 - (
                    prm["TAX.IS_EXO_A1_5"] if a <= prm["TAX.IS_EXO_A1_5_FIN_AN"]
                    else prm["TAX.IS_EXO_A6_10"] if a <= prm["TAX.IS_EXO_A6_10_FIN_AN"]
                    else 0.0
                )
            ),
        )
        for a in annees_test
    ]
    ctx["journal"].append("É10 fiscalité : IS effectif " +
                          " ; ".join(f"an {a}: {t*100:.2f} %" for a, t in barême))


def etape_11_scurve(ctx):
    """ÉTAPE 11/30 — COURBE EN S DES DÉCAISSEMENTS CAPEX.
    CONVENTION (registre CONV.SCURVE) : 6 tranches 10/20/24/22/16/8 %,
    interpolation linéaire mensuelle sur 67 mois.
    CONTRÔLES : somme des poids = 1 exactement ; cumul monotone."""
    prm = ctx["prm"]
    w = poids_scurve(duree_construction_mois(prm), prm["CONV.SCURVE"])
    assert abs(sum(w) - 1.0) < 1e-12
    cum = 0.0
    for x in w:
        assert x >= -1e-15
        cum += x
    ctx["scurve"] = w
    ctx["journal"].append(f"É11 courbe en S : {len(w)} poids mensuels, somme = {sum(w):.12f}")


def etape_12_phase_p0(ctx):
    """ÉTAPE 12/30 — PHASE P0 : DEVEX + EARLY WORKS, ROLL-UP SHL DÉV.
    MÉTHODE : DEVEX uniforme 53 mois (01/2023 -> FC) ; early works 15 mois
    dès 09/2025 ; chaque décaissement capitalisé au taux SHL dév. 8,75 %
    (mensuel équivalent) jusqu'au FC. Le solde au FC est un CRÉDIT D'EQUITY
    (les actionnaires ont déjà investi) ; les intérêts (roll-up) sont un
    EMPLOI du TPC."""
    _flux, balance, rollup, principal = _echeancier_p0(ctx["prm"])
    ctx["p0"] = {"balance_fc": balance, "rollup": rollup, "principal": principal}
    ctx["journal"].append(
        f"É12 P0 : principal {principal:.4f} + roll-up {rollup:.4f} "
        f"= crédit equity au FC {balance:.4f} MEUR")


def etape_13_regle_financement_mensuel(ctx):
    """ÉTAPE 13/30 — RÈGLE DE FINANCEMENT MENSUEL P1.
    RÈGLE (CONV.EQUITY_FIRST) : mois 1-5 (pré-FC) equity SEULE — la dette
    n'existe pas encore ; post-FC : equity d'abord jusqu'à épuisement, puis
    tirages de dette au prorata du headroom des deux facilités.
    Cette règle est appliquée DANS le point fixe (étape 18) ; ici l'agent
    la VÉRIFIE sur le résultat : dette pré-FC strictement nulle."""
    ctx["journal"].append("É13 règle equity-first déclarée ; vérification post-étape 18")


def etape_14_idc(ctx):
    """ÉTAPE 14/30 — IDC RÉELS.
    MÉTHODE : chaque mois post-FC, intérêts = solde tiré x taux mensuel
    équivalent ((1+r)^(1/12)-1) ; intérêts CAPITALISÉS (ajoutés au solde) —
    aucun paiement cash pendant le chantier. AUCUNE approximation en
    pourcentage forfaitaire n'est admise (interdit par D3)."""
    r_di_m = taux_mensuel(ctx["taux"]["di"], ctx["prm"]["CONV.MOIS_PAR_AN"])
    ctx["journal"].append(f"É14 IDC : taux mensuel intl = {r_di_m*100:.6f} % "
                          "(composition exacte, capitalisation mensuelle)")


def etape_15_frais(ctx):
    """ÉTAPE 15/30 — FRAIS DE FINANCEMENT.
    UPFRONTS au FC sur facilités ENGAGÉES : intl (1,50 % + IFC 0,50 %),
    locale (1,50 % + BM 0,90 %). COMMITMENT mensuels sur NON-TIRÉ :
    intl 1,35 %/an ; locale (1,50 + BM 0,25) %/an. La courbe en S laissant
    l'essentiel non tiré longtemps, les commitments pèsent structurellement
    plus lourd que les upfronts — l'agent le vérifiera à l'étape 18."""
    ctx["journal"].append("É15 frais : upfronts au FC sur l'engagé ; commitments mensuels sur le non-tiré")


def etape_16_tva(ctx):
    """ÉTAPE 16/30 — TVA : DEUX CAS STRUCTURELS + COMPARATIF DE TAUX.
    CAS A : TVA hors base de financement (aucun flux TVA dans le modèle).
    CAS B : TVA décaissée sur le CAPEX mensuel, remboursée par l'État
    24 mois plus tard ; les remboursements pré-COD réduisent le besoin,
    la créance résiduelle au COD est FINANCÉE (emploi du TPC) puis
    remboursée en exploitation (ans 1-2). EXIGENCE : exécuter B à 19,50 %
    ET 19,25 % — la thèse « seul le portage compte, pas le nominal » doit
    ressortir du CALCUL, pas d'une affirmation."""
    ctx["scenarios"] = [("A", "A", ctx["prm"]["TAX.TVA_TAUX"]),
                       ("B", "B_19.50", ctx["prm"]["CONV.SCENARIO_TVA_B1950"]),
                       ("B", "B_19.25", ctx["prm"]["CONV.SCENARIO_TVA_B1925"])]
    ctx["journal"].append("É16 scénarios TVA : A, B@19,50 %, B@19,25 % (comparatif imposé)")


def etape_17_dsra(ctx):
    """ÉTAPE 17/30 — DSRA AU COD.
    DÉFINITION : 6 mois du service de dette annuel post-COD, financée par
    le dernier tirage. CIRCULARITÉ LOCALE : la DSRA dépend du service, qui
    dépend du solde, qui inclut la DSRA -> sous-point-fixe interne (résolu
    dans l'étape 18). LIBÉRATION : dernière année de service (an 16)."""
    ctx["journal"].append("É17 DSRA : 6 mois de DS, sous-point-fixe au COD, libération an 16")


def etape_18_point_fixe_tpc(ctx):
    """ÉTAPE 18/30 — POINT FIXE GLOBAL DU TPC (CŒUR DE LA PHASE P1).
    ÉQUATION : TPC = Directs + Roll-up P0 + IDC + Upfronts + Commitments
    + DSRA + Créance TVA(Cas B), avec Equity = 25 % TPC et Facilités =
    75 % TPC. MÉTHODE : itération TPC_{k+1} = Emplois(TPC_k) jusqu'à
    |Δ| < CONV.EPS_TPC, puis PASSE STRICTE de validation (tout dépassement
    de facilité = REFUS). CONTRÔLES : emplois = ressources à 1e-2 près ;
    dette pré-FC = 0 (vérifie l'étape 13) ; commitments > upfronts (É15)."""
    resultats = {}
    for cas, etiquette, taux_tva in ctx["scenarios"]:
        prm_cas = dict(ctx["prm"])
        prm_cas["CONV.TVA_CAS"] = cas
        prm_cas["TAX.TVA_TAUX"] = taux_tva
        constr = point_fixe_construction(prm_cas, cas, verbose=False)
        emplois = sum(constr.detail_tpc.values())
        ressources = constr.equity_totale + constr.solde_di_cod + constr.solde_dl_cod
        assert abs(emplois - ressources) < prm_cas["CONV.EMPLOIS_RESSOURCES_TOL"], \
            f"{etiquette}: emplois != ressources"
        mois_fc = mois_fc_construction(prm_cas)
        dette_pre_fc = sum(L.tirage_di + L.tirage_dl for L in constr.lignes if L.mois <= mois_fc)
        assert dette_pre_fc == 0.0, f"{etiquette}: dette tirée avant FC"
        assert constr.commitments_total > constr.upfronts_total, \
            f"{etiquette}: hiérarchie frais inattendue"
        resultats[etiquette] = {"prm": prm_cas, "constr": constr}
        ctx["journal"].append(
            f"É18 [{etiquette}] TPC = {constr.tpc:.4f} MEUR "
            f"({constr.iterations_pf} it., IDC {constr.idc_total_di + constr.idc_total_dl:.4f}, "
            f"DSRA {constr.dsra:.4f}, E=R PASS)")
    ctx["res"] = resultats


def etape_19_dette_exacte(ctx):
    """ÉTAPE 19/30 — TABLEAUX D'AMORTISSEMENT EXACTS.
    MÉTHODE : annuités MENSUELLES constantes par tranche sur les mensualités
    restantes (tenor x 12 - 62), agrégées par année : intérêts, principal,
    encours. CONTRÔLE : l'encours final de chaque tranche retombe à ~0."""
    for etiquette, r in ctx["res"].items():
        agreg, n_ans = tableaux_dette(r["prm"], r["constr"])
        derniere = agreg[n_ans]
        assert abs(derniere[2]) < 1e-6, f"{etiquette}: encours final non nul"
        r["dette"] = agreg
        ctx["journal"].append(
            f"É19 [{etiquette}] service an 1 = {agreg[1][0] + agreg[1][1]:.4f} MEUR ; "
            f"{n_ans} années de service ; encours final = {derniere[2]:.2e}")


def etape_20_passthrough(ctx):
    """ÉTAPE 20/30 — CHARGES PASS-THROUGH (SORTIES CALCULÉES).
    RÈGLE : O&M charge rembourse (O&M + E&S) à l'euro près ; Water charge
    rembourse la redevance d'eau ; mêmes indexations que les coûts —
    zéro marge, zéro risque transféré. Ce sont deux des trois composantes
    « à déterminer » du cahier des charges : les voici DÉTERMINÉES."""
    r_om, r_water = charges_passthrough(ctx["prm"])
    ctx["passthrough"] = (r_om, r_water)
    ctx["journal"].append(f"É20 pass-through : O&M = {r_om:.6f} ; "
                          f"Water = {r_water:.6f} EUR/kW/mois (année 1)")


def etape_21_revenus(ctx):
    """ÉTAPE 21/30 — MODÈLE DE REVENUS.
    Revenu_a = base(kW) x 12 x [CC x 1,01^(a-1) + OM x 1,02^(a-1)
    + WAT x 1,02^(a-1)]. La Capacity Charge CC est L'INCONNUE de
    l'équation maîtresse (étape 25). DÉMONSTRATION (valeur d'essai
    CC = 60, étiquetée NON-TARIF) sur le Cas A pour vérifier la mécanique."""
    r = ctx["res"]["A"]
    annees, _ = simuler_exploitation(r["prm"], r["constr"], 60.0)
    ctx["journal"].append(
        f"É21 démonstration (CC d'essai 60, PAS le tarif) : revenu an 1 = "
        f"{annees[0].revenu_total:.4f} MEUR ; EBITDA = {annees[0].ebitda:.4f}")


def etape_22_fiscalite_annuelle(ctx):
    """ÉTAPE 22/30 — FISCALITÉ ANNUELLE EN EXPLOITATION.
    CHAÎNE : base IS = EBITDA - amortissement (base TPC - DSRA - créance
    TVA) - intérêts senior - intérêts SHL déductibles (double test de
    sous-capitalisation) ; IS = max(0, base x taux effectif de l'escalier).
    CONTRÔLE (démonstration Cas A, CC essai 60) : la marche an 10 -> 11
    (16,5 % -> 33 %) doit être visible dans l'IS."""
    r = ctx["res"]["A"]
    annees, _ = simuler_exploitation(r["prm"], r["constr"], 60.0)
    is10, is11 = annees[9].impot_is, annees[10].impot_is
    assert is11 > is10, "marche fiscale an 10->11 non détectée"
    ctx["journal"].append(f"É22 marche fiscale (démo) : IS an 10 = {is10:.3f} -> "
                          f"an 11 = {is11:.3f} MEUR (escalier vérifié)")


def etape_23_bfr_cfads(ctx):
    """ÉTAPE 23/30 — BFR ET CFADS.
    BFR = clients 60 j sur revenus - fournisseurs 60 j sur OPEX ; ΔBFR an 1
    = choc unique qui creuse le DSCR minimum ; libération intégrale en fin
    de PPA. CFADS = EBITDA - IS - ΔBFR (+ remboursements TVA en Cas B).
    CONTRÔLE (démo) : ΔBFR an 2 << ΔBFR an 1."""
    r = ctx["res"]["A"]
    annees, _ = simuler_exploitation(r["prm"], r["constr"], 60.0)
    assert annees[1].delta_bfr < 0.1 * annees[0].delta_bfr
    ctx["journal"].append(f"É23 BFR (démo) : ΔBFR an 1 = {annees[0].delta_bfr:.3f} ; "
                          f"an 2 = {annees[1].delta_bfr:.3f} MEUR (choc unique confirmé)")


def etape_24_cascade(ctx):
    """ÉTAPE 24/30 — CASCADE DE DISTRIBUTION.
    ORDRE après service de la dette (+ libérations DSRA/BFR) :
    (1) intérêts SHL en cash (RAS dette 0 %) — l'impayé CAPITALISE ;
    (2) sweep intégral du principal SHL ;
    (3) dividendes nets de RAS (escalier 7,5/11,25/15 %).
    CONTRÔLE (démo) : le solde SHL est décroissant après l'an 1."""
    r = ctx["res"]["A"]
    annees, _ = simuler_exploitation(r["prm"], r["constr"], 60.0)
    assert annees[5].solde_shl_fin <= annees[1].solde_shl_fin
    ctx["journal"].append("É24 cascade : intérêts SHL -> sweep principal -> dividendes nets (démo conforme)")


def etape_25_equation_maitresse(ctx):
    """ÉTAPE 25/30 — L'ÉQUATION MAÎTRESSE (LE TARIF EST L'INCONNUE).
    Φ(CC) = Σ_flux [ CF_t(CC) / (1 + TRI_cible)^t ]  et l'on cherche
    CC* tel que Φ(CC*) = 0, où les CF_t sont TOUS les flux actionnaires :
    P0 (DEVEX, early works), P1 (injections cash mensuelles, primes MIGA),
    P2 (intérêts SHL + principal SHL + dividendes nets, fin d'année).
    PROPRIÉTÉ EXPLOITÉE : Φ est strictement croissante en CC (plus de
    revenu -> plus de distributions) -> racine unique si encadrée.
    CONTRÔLE : Φ(borne_min) < 0 < Φ(borne_max) vérifié à l'étape 26."""
    prm = ctx["prm"]
    ctx["journal"].append(
        f"É25 équation : Φ(CC) = NPV@{prm['EQ.TRI_CIBLE_A']*100:.0f} % des flux "
        f"actionnaires 2023 -> fin PPA ; inconnue = Capacity Charge (EUR/kW/mois)")


def etape_26_dichotomie_securisee(ctx):
    """ÉTAPE 26/30 — RÉSOLUTION PAR DICHOTOMIE SÉCURISÉE.
    ALGORITHME : vérifier Φ(a)xΦ(b) < 0 (sinon RefusCertification, JAMAIS
    de valeur par défaut) ; puis bisection jusqu'à |b-a| < CONV.EPS_TARIF.
    Chaque évaluation de Φ = une simulation complète des 35 années.
    Exécuté pour les 3 scénarios."""
    for etiquette, r in ctx["res"].items():
        journal_solveur = []
        r_cap, r_tri, r_dscr, contrainte = resoudre_tarif(
            r["prm"], r["constr"], journal_solveur)
        r.update({"r_cap": r_cap, "r_tri": r_tri, "r_dscr": r_dscr,
                  "contrainte": contrainte})
        ctx["journal"].append(f"É26 [{etiquette}] r_TRI = {r_tri:.6f} ; "
                              f"r_DSCR = {r_dscr:.6f} EUR/kW/mois")


def etape_27_arbitrage_contraintes(ctx):
    """ÉTAPE 27/30 — ARBITRAGE DES DEUX CONTRAINTES.
    RÈGLE SOUVERAINE : le tarif certifié = max(r_TRI, r_DSCR) ; la
    contrainte mordante est identifiée et rapportée. Si le plancher
    bancaire mordait (r_DSCR > r_TRI), le TRI dépasserait la cible :
    situation à documenter explicitement, jamais à masquer."""
    for etiquette, r in ctx["res"].items():
        ctx["journal"].append(f"É27 [{etiquette}] contrainte mordante : {r['contrainte']} ; "
                              f"CC certifiée = {r['r_cap']:.6f} EUR/kW/mois")


def etape_28_covenants_tri(ctx):
    """ÉTAPE 28/30 — COVENANTS ET RENDEMENTS AU TARIF CERTIFIÉ.
    CALCULS : DSCR annuel + minimum, LLCR, PLCR (actualisation au coût
    moyen pondéré de la dette), gearing ; TRI A et TRI B SÉPARÉMENT sur
    leurs quotes-parts de flux. CONTRÔLES : NPV(cible) ~ 0 ; DSCR min >=
    plancher ; |TRI - cible| < 1 pb pour A et B."""
    prm = ctx["prm"]
    for etiquette, r in ctx["res"].items():
        phi, annees, flux = _phi_npv(r["prm"], r["constr"], r["r_cap"])
        cov = covenants(r["prm"], r["constr"], annees)
        tri_a = exiger_tri([(t, cf * prm["EQ.PART_A"]) for t, cf in flux], f"TRI A {etiquette}", prm)
        tri_b = exiger_tri([(t, cf * prm["EQ.PART_B"]) for t, cf in flux], f"TRI B {etiquette}", prm)
        assert abs(phi) < 1e-3, f"{etiquette}: NPV résiduel {phi}"
        assert cov["dscr_min"][1] >= prm["FIN.MIN_DSCR"] - 1e-9
        assert abs(tri_a - prm["EQ.TRI_CIBLE_A"]) < 1e-4
        assert abs(tri_b - prm["EQ.TRI_CIBLE_B"]) < 1e-4
        r.update({"annees": annees, "flux": flux, "cov": cov,
                  "tri_a": tri_a, "tri_b": tri_b, "phi": phi})
        a_min, v_min = cov["dscr_min"]
        ctx["journal"].append(
            f"É28 [{etiquette}] DSCR min {v_min:.4f} (an {a_min}) ; LLCR {cov['llcr']:.4f} ; "
            f"PLCR {cov['plcr']:.4f} ; gearing {cov['gearing']*100:.2f} % ; "
            f"TRI A {tri_a*100:.4f} % ; TRI B {tri_b*100:.4f} %")


def etape_29_exports_tests(ctx):
    """ÉTAPE 29/30 — EXPORTS AUDITABLES + TESTS D'INTÉGRITÉ.
    EXPORTS : TSV mensuels P1 et annuels P2 par scénario ; rapport texte ;
    tout est ré-indexé dans le RAG. TESTS EXÉCUTÉS : (a) refus de
    certifier sur encadrement invalide ; (b) cohérence TSV <-> mémoire
    (IDC, dette au COD)."""
    import csv as _csv
    for etiquette, r in ctx["res"].items():
        suf = etiquette.replace("%", "").replace(",", "_")
        export_construction_csv(r["constr"], f"{OUT}/construction_mensuelle_{suf}.tsv")
        export_ops_csv(r["annees"], f"{OUT}/exploitation_annuelle_{suf}.tsv")
        with open(f"{OUT}/construction_mensuelle_{suf}.tsv") as f:
            rows = list(_csv.DictReader(f, delimiter="\t"))
        idc_csv = sum(float(x["idc_intl"]) + float(x["idc_locale"]) for x in rows)
        idc_mem = r["constr"].idc_total_di + r["constr"].idc_total_dl
        assert abs(idc_csv - idc_mem) < 1e-3, f"{etiquette}: TSV incohérent"
    # Test de refus : bornes toutes deux au-dessus de la racine
    prm_refus = dict(ctx["res"]["A"]["prm"])
    prm_refus["CONV.BORNE_TARIF_MIN"] = 250.0
    prm_refus["CONV.BORNE_TARIF_MAX"] = 300.0
    try:
        resoudre_tarif(prm_refus, ctx["res"]["A"]["constr"], [])
        raise AssertionError("le solveur aurait dû refuser")
    except RefusCertification:
        pass
    ctx["journal"].append("É29 exports TSV écrits et vérifiés ; test de REFUS : PASS")


def etape_30_verdict_non_regression(ctx):
    """ETAPE 30/30 -- VERDICT AVEUGLE.

    Version expurgee pour transmission a une IA tierce.
    Les controles de non-regression chiffres et les resultats finaux ne sont
    pas publies dans cette source. Les objets calcules restent disponibles
    en memoire pour l'IA qui execute le moteur.
    """
    lignes = [
        "",
        "=" * 96,
        "VERDICT FINAL AVEUGLE -- RESULTATS NON PUBLIES PAR CETTE SOURCE",
        "=" * 96,
        "Le moteur a calcule les scenarios en memoire.",
        "Les valeurs finales de TPC, tarif, DSCR, TRI, LLCR et PLCR ne sont pas imprimees.",
        "Une IA tierce doit inspecter les objets ctx['res'] et recalculer elle-meme les sorties.",
        "Statut contractuel : PRE-FC -- suspensif aux conditions documentaires.",
        "Classification : CONFIDENTIEL -- Diffusion reservee a l'Etat.",
        "=" * 96,
    ]
    ctx["journal"] += lignes
    ctx["verdict_pass"] = None

# ============================================================================
# ORCHESTRATEUR : exécute les 30 étapes dans l'ordre, écrit le rapport
# ============================================================================

ETAPES = [
    etape_01_charte, etape_02_rag, etape_03_mcp, etape_04_registre,
    etape_05_coherence_intrants, etape_06_ontologie_temps,
    etape_07_ontologie_technique, etape_08_ontologie_couts,
    etape_09_ontologie_financement, etape_10_ontologie_fiscale,
    etape_11_scurve, etape_12_phase_p0, etape_13_regle_financement_mensuel,
    etape_14_idc, etape_15_frais, etape_16_tva, etape_17_dsra,
    etape_18_point_fixe_tpc, etape_19_dette_exacte, etape_20_passthrough,
    etape_21_revenus, etape_22_fiscalite_annuelle, etape_23_bfr_cfads,
    etape_24_cascade, etape_25_equation_maitresse,
    etape_26_dichotomie_securisee, etape_27_arbitrage_contraintes,
    etape_28_covenants_tri, etape_29_exports_tests,
    etape_30_verdict_non_regression,
]


def executer_metaprompt(mcp_externe: "InterfaceMCP | None" = None) -> dict:
    """Point d'entrée pour le système RAG-MCP-Agents de Claude Code.
    L'agent PEUT passer son InterfaceMCP pré-liée (EF-01 : outils réels
    uniquement). Retourne le contexte complet (résultats, journal, RAG)."""
    ctx: dict[str, Any] = {"journal": []}
    if mcp_externe is not None:
        ctx["mcp"] = mcp_externe
    print("HYDRO500 — MÉTA-PROMPT 30 ÉTAPES — exécution par agent")
    print("=" * 96)
    for i, etape in enumerate(ETAPES, 1):
        if i == 3 and "mcp" in ctx:   # MCP externe déjà lié : on le valide quand même
            pass
        try:
            etape(ctx)
        except RefusCertification as e:
            ctx["journal"].append(f"É{i:02d} *** REFUS DE CERTIFIER *** : {e}")
            print("\n".join(ctx["journal"]))
            raise
        print(f"  [{i:02d}/30] {etape.__name__} : OK")
    rapport = "\n".join(ctx["journal"])
    with open(f"{OUT}/rapport_metaprompt.txt", "w", encoding="utf-8") as f:
        f.write(rapport + "\n")
    ctx["rag"].indexer("rapport", rapport)
    print()
    print(rapport)
    print(f"\nRapport : {OUT}/rapport_metaprompt.txt")
    return ctx




# ============================================================================
# CLI AVEUGLE AUTONOME -- AUCUN RESULTAT FINANCIER FINAL N'EST PUBLIE
# ============================================================================
import argparse as _argparse
import contextlib as _contextlib
import json as _json
import os as _os

_REQUIRED_BLIND_FUNCTIONS = [
    "registre", "registre_parametres_certifies", "as_dict",
    "ym_tuple", "mois_entre", "mois_fc_construction", "duree_construction_mois",
    "debut_p1_annees",
    "poids_scurve", "_echeancier_p0",
    "_simuler_une_passe", "point_fixe_construction", "tableaux_dette",
    "charges_passthrough", "simuler_exploitation", "covenants",
    "flux_actionnaires_complets", "changements_signe_flux", "npv", "tri", "exiger_tri",
    "_phi_npv", "_dscr_min",
    "resoudre_tarif", "executer_cas", "executer_metaprompt",
]

_SCENARIO_CONFIG_AVEUGLE = {
    "A": {"cas_tva": "A", "tax_tva_key": None},
    "B_19.50": {"cas_tva": "B", "tax_tva_key": "CONV.SCENARIO_TVA_B1950"},
    "B_19.25": {"cas_tva": "B", "tax_tva_key": "CONV.SCENARIO_TVA_B1925"},
}

def _blind_json_safe(value):
    """Convertit recursivement les objets moteur en structures JSON."""
    if isinstance(value, float):
        return value
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return [_blind_json_safe(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _blind_json_safe(v) for k, v in value.items()}
    if hasattr(value, "__dict__"):
        return {str(k): _blind_json_safe(v) for k, v in vars(value).items()}
    return str(value)

def blind_registre_parametres():
    """Expose le registre sous forme de liste de dictionnaires pour les audits IA."""
    return [
        {
            "code": p.code,
            "valeur": p.valeur,
            "unite": p.unite,
            "source": p.source,
            "statut": p.statut,
            "note": p.note,
        }
        for p in registre()
    ]

def registre_parametres_certifies():
    """Alias public stable pour les agents IA qui auditent le moteur."""
    return blind_registre_parametres()

def blind_integrity():
    """Controle l'integrite structurelle du moteur autonome sans publier les resultats."""
    present = {name: name in globals() for name in _REQUIRED_BLIND_FUNCTIONS}
    params = registre()
    statuses = {}
    for p in params:
        statuses[p.statut] = statuses.get(p.statut, 0) + 1
    line_count = None
    try:
        with open(__file__, encoding="utf-8") as f:
            line_count = len(f.read().splitlines())
    except OSError:
        pass
    return {
        "script": __file__,
        "line_count": line_count,
        "standalone": True,
        "engine_embedded": True,
        "required_functions": present,
        "all_required_functions_present": all(present.values()),
        "parameter_count": len(params),
        "parameter_status_counts": statuses,
        "results_are_not_printed_by_cli": True,
        "status": "COMPLETE" if all(present.values()) else "INCOMPLETE",
    }

def blind_prepare_params(scenario="B_19.25"):
    """Prepare les parametres d'un scenario aveugle reconnu."""
    if scenario not in _SCENARIO_CONFIG_AVEUGLE:
        raise ValueError(f"Scenario inconnu: {scenario}")
    prm = as_dict(registre())
    cfg = _SCENARIO_CONFIG_AVEUGLE[scenario]
    if cfg["tax_tva_key"] is not None:
        prm["TAX.TVA_TAUX"] = prm[cfg["tax_tva_key"]]
    return prm, cfg["cas_tva"]

def blind_calculer_en_memoire(scenario="B_19.25"):
    """Retourne les objets calcules. La CLI ne les imprime pas."""
    prm, cas_tva = blind_prepare_params(scenario)
    with _contextlib.redirect_stdout(io.StringIO()):
        constr = point_fixe_construction(prm, cas_tva, verbose=False)
        journal = []
        r_cap, r_tri, r_dscr, contrainte = resoudre_tarif(prm, constr, journal)
        annees, flux_ops = simuler_exploitation(prm, constr, r_cap)
        cov = covenants(prm, constr, annees)
        flux = flux_actionnaires_complets(prm, constr, flux_ops)
        tri_total = exiger_tri(flux, f"flux actionnaires totaux {scenario}", prm)
        flux_a = [(t, cf * prm["EQ.PART_A"]) for (t, cf) in flux]
        flux_b = [(t, cf * prm["EQ.PART_B"]) for (t, cf) in flux]
        tri_a = exiger_tri(flux_a, f"flux actionnaire A {scenario}", prm)
        tri_b = exiger_tri(flux_b, f"flux actionnaire B {scenario}", prm)
        passthrough = charges_passthrough(prm)
    r_om, r_water = passthrough
    dscr_year, dscr_value = cov["dscr_min"]
    dscr_pre_is_year, dscr_pre_is_value = cov["dscr_pre_is_min"]
    dscr_post_is_year, dscr_post_is_value = cov["dscr_post_is_min"]
    tarif_total = r_cap + r_om + r_water
    return {
        "scenario": scenario,
        "params": prm,
        "construction": constr,
        "tpc": constr.tpc,
        "capacity_charge": r_cap,
        "o_and_m_charge": r_om,
        "water_charge": r_water,
        "tarif_total": tarif_total,
        "r_tri": r_tri,
        "r_dscr": r_dscr,
        "contrainte": contrainte,
        "annees": annees,
        "flux_ops": flux_ops,
        "flux_actionnaires": flux,
        "tri_total_actionnaires": tri_total,
        "tri_actionnaire_a": tri_a,
        "tri_actionnaire_b": tri_b,
        "covenants": cov,
        "dscr_min": dscr_value,
        "dscr_min_year": dscr_year,
        "dscr_pre_is_min": dscr_pre_is_value,
        "dscr_pre_is_min_year": dscr_pre_is_year,
        "dscr_post_is_min": dscr_post_is_value,
        "dscr_post_is_min_year": dscr_post_is_year,
        "llcr": cov["llcr"],
        "plcr": cov["plcr"],
        "gearing": cov["gearing"],
        "pass_through": passthrough,
        "journal_solveur": journal,
    }

def blind_self_test(scenario="B_19.25"):
    """Execute les controles fonctionnels aveugles d'un scenario."""
    result = blind_calculer_en_memoire(scenario)
    prm = result["params"]

    class _MCPProbe:
        def __init__(self):
            self.called = False

        def appeler(self, outil, **kwargs):
            self.called = True
            return {"statut": "OK", "outil": outil, "kwargs": kwargs}

    mcp_probe = _MCPProbe()
    ctx_mcp = {"mcp": mcp_probe, "journal": []}
    etape_03_mcp(ctx_mcp)

    checks = {
        "integrity_complete": blind_integrity()["status"] == "COMPLETE",
        "scenario_reconnu": scenario in _SCENARIO_CONFIG_AVEUGLE,
        "time_fc_derived_from_registry": (
            mois_fc_construction(prm) == prm["CONV.MOIS_FC_CONSTRUCTION"]
        ),
        "time_cod_drives_construction_duration": (
            duree_construction_mois(prm) == prm["TIME.CONST_DUREE"]
        ),
        "time_p1_start_derived_from_registry": abs(debut_p1_annees(prm) - 4.0) < 1e-12,
        "time_p0_fc_index_derived_from_registry": mois_entre(prm["TIME.P0_DEBUT"], prm["TIME.FC"]) == 52,
        "flux_ops_timing_is_active": (
            abs(
                t_ops({**prm, "CONV.FLUX_OPS_TIMING": "milieu d'annee"}, 1)
                - (t_ops(prm, 1) - prm["CONV.ACTUALISATION_MILIEU_MOIS"])
            )
            < 1e-12
        ),
        "equity_first_declared_and_used": prm["CONV.EQUITY_FIRST"] is True,
        "dscr_convention_declared": (
            prm.get("CONV.DSCR_CONVENTION")
            == "DUAL_PRE_IS_REFERENCE_AND_POST_TAX_COVENANT"
        ),
        "day_count_convention_declared": prm.get("CONV.DAY_COUNT_BFR") == 365.0,
        "unit_factors_distinct_and_declared": (
            prm.get("CONV.KW_PAR_MW") == 1000.0
            and prm.get("CONV.MWH_PAR_GWH") == 1000.0
            and prm.get("CONV.KWH_PAR_MWH") == 1000.0
        ),
        "passthrough_indexation_documented": (
            prm.get("CONV.PASSTHROUGH_INDEXATION") == "contrat_IDX_vs_couts_inflation_CM"
        ),
        "base_facturation_is_formula_driver": (
            prm.get("REV.BASE_FACTURATION") == prm.get("TECH.MW_DISPONIBLES")
            and prm.get("CONV.MOIS_PAR_AN") == 12.0
        ),
        "miga_timing_convention_declared": (
            prm.get("CONV.MIGA_PRIME_TIMING") == "prorata_mensuel_non_compose"
        ),
        "devex_profile_documented": prm.get("CONV.PROFIL_DEVEX") == "uniforme_P0_debut_FC_inclus",
        "tax_loss_carryforward_explicitly_arbitrated": (
            prm.get("TAX.DEFICIT_REPORT_ACTIVE") is False
            and prm.get("TAX.DEFICIT_REPORT_DUREE") == 0
        ),
        "mcp_existing_instance_preserved": ctx_mcp["mcp"] is mcp_probe and mcp_probe.called,
        "dscr_timing_convention_active": prm.get("CONV.DSCR_TIMING") == "annuel_fin_exercice",
        "irr_flux_conventionnels": changements_signe_flux(
            result["flux_actionnaires"],
            round_decimales=prm["CONV.SIGNE_FLUX_ROUND_DECIMALES"],
        ) <= 1,
        "dscr_formula_pre_is_verified": all(
            L.dscr_pre_is is None
            or abs(L.dscr_pre_is - (L.ebitda - L.delta_bfr + L.tva_remb) / L.ds_senior) < 1e-10
            for L in result["annees"] if L.ds_senior > 1e-9
        ),
        "dscr_formula_post_is_verified": all(
            L.dscr_post_is is None
            or abs(L.dscr_post_is - (L.cfads_pre_is - L.impot_is) / L.ds_senior) < 1e-10
            for L in result["annees"] if L.ds_senior > 1e-9
        ),
        "dscr_bridge_pre_to_post_is_verified": all(
            L.dscr_pre_is is None
            or abs((L.dscr_pre_is - L.dscr_post_is) - L.impot_is / L.ds_senior) < 1e-10
            for L in result["annees"] if L.ds_senior > 1e-9
        ),
        "legacy_dscr_is_post_is": abs(result["dscr_min"] - result["dscr_post_is_min"]) < 1e-12,
        "construction_object_created": result["construction"] is not None,
        "construction_monthly_lines_present": len(getattr(result["construction"], "lignes", [])) > 0,
        "operating_years_present": len(result["annees"]) == result["params"]["TIME.PPA_DUREE"],
        "solver_journal_present": len(result["journal_solveur"]) > 0,
        "covenants_object_created": isinstance(result["covenants"], dict),
        "shareholder_cashflow_present": len(result["flux_actionnaires"]) > 0,
        "financial_results_not_printed": True,
    }
    return {
        "execution_status": "PASSED" if all(checks.values()) else "FAILED",
        "scenario": scenario,
        "important": (
            "Le moteur a ete execute en memoire, mais TPC, tarif, DSCR, TRI, "
            "LLCR et PLCR ne sont pas publies."
        ),
        "checks": checks,
    }

def blind_export_artifacts():
    """Execute le pipeline 30 etapes et publie seulement la preuve des artefacts."""
    _os.makedirs(OUT, exist_ok=True)
    with _contextlib.redirect_stdout(io.StringIO()):
        executer_metaprompt()
    files = sorted(
        name for name in _os.listdir(OUT)
        if _os.path.isfile(_os.path.join(OUT, name))
    )
    return {
        "execution_status": "PASSED",
        "pipeline": "executer_metaprompt",
        "out_dir": OUT,
        "file_count": len(files),
        "files": files,
        "financial_results_printed_to_stdout": False,
        "note": (
            "Les artefacts peuvent contenir des traces calculees ; la CLI ne publie pas "
            "les resultats financiers finaux."
        ),
    }

def blind_methodology():
    """Retourne la methodologie inspectable sans publier de valeur financiere."""
    return {
        "principe": "Moteur certifie HYDRO500 autonome, interface CLI aveugle.",
        "interdiction": "Aucun resultat financier final n'est publie par defaut.",
        "fonctions_a_inspecter": _REQUIRED_BLIND_FUNCTIONS,
        "scenarios": list(_SCENARIO_CONFIG_AVEUGLE.keys()),
        "mode_calcul": [
            "registre -> as_dict",
            "point_fixe_construction",
            "resoudre_tarif",
            "simuler_exploitation",
            "covenants",
            "flux_actionnaires_complets",
            "tri",
        ],
    }

def blind_main(argv=None):
    """Point d'entree CLI aveugle du moteur autonome."""
    parser = _argparse.ArgumentParser(description="HYDRO500 moteur certifie aveugle autonome")
    parser.add_argument("--scenario", default="B_19.25", choices=sorted(_SCENARIO_CONFIG_AVEUGLE))
    parser.add_argument("--integrity", action="store_true")
    parser.add_argument("--parameters", action="store_true")
    parser.add_argument("--methodology", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--export-artifacts", action="store_true")
    args = parser.parse_args(argv)
    if args.integrity:
        payload = blind_integrity()
    elif args.parameters:
        payload = blind_registre_parametres()
    elif args.methodology:
        payload = blind_methodology()
    elif args.self_test:
        payload = blind_self_test(args.scenario)
    elif args.export_artifacts:
        payload = blind_export_artifacts()
    else:
        payload = {
            "script": __file__,
            "objet": "Moteur certifie HYDRO500 autonome avec CLI aveugle",
            "usage": ["--integrity", "--parameters", "--methodology", "--self-test", "--export-artifacts"],
            "resultats_financiers_publies": False,
        }
    print(_json.dumps(_blind_json_safe(payload), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    blind_main()
