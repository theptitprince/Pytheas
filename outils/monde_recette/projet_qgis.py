# ETDEL © 2026 — projet QGIS de relecture d'un maître par ETDEL : couches du maître sur l'orthophoto, prêtes à corriger
"""Prépare le contrôle visuel d'un maître avant un gel (docs/30_monde.md, § 7.6.3, § 7.8.1) : un projet QGIS qui ouvre
le maître de la zone, en Lambert Manche, sur l'orthophoto de l'IGN.

    "C:\\Program Files\\QGIS 3.44.15\\bin\\python-qgis-ltr.bat" outils\\monde_recette\\projet_qgis.py <zone> <dossier des dalles d'orthophoto>

Se lance avec le Python de QGIS (PyQGIS), depuis la racine de la copie de travail, sans ouvrir de fenêtre.
Sortie : build/apercus/<zone>/relecture_<zone>.qgz et l'assemblage virtuel des dalles (ortho.vrt), à côté.
Le projet pointe sur le maître lui-même (maitres/<zone>/maitre.gpkg) : ce qu'on y corrige est le maître.
"""

import os
import sys
from pathlib import Path

from osgeo import gdal
from qgis.core import (Qgis, QgsApplication, QgsCoordinateReferenceSystem, QgsFillSymbol, QgsLineSymbol, QgsProject,
                       QgsRasterLayer, QgsSingleSymbolRenderer, QgsVectorLayer)

gdal.UseExceptions()
RACINE = Path(__file__).resolve().parents[2]
# Couleurs des aperçus du squelette (outils/monde_s57/squelette.py), pour que la carte se lise de la même façon.
STYLES = {
    "LNDARE_A": QgsFillSymbol.createSimple({"color": "0,170,0,40", "outline_color": "0,170,0", "outline_width": "0.3"}),
    "DRGARE_A": QgsFillSymbol.createSimple({"color": "0,120,255,40", "outline_color": "0,120,255", "outline_width": "0.3"}),
    "SLCONS_A": QgsFillSymbol.createSimple({"color": "255,0,255,70", "outline_color": "255,0,255", "outline_width": "0.5"}),
    "SLCONS_L": QgsLineSymbol.createSimple({"color": "255,0,0", "width": "0.7"}),
    "COALNE_L": QgsLineSymbol.createSimple({"color": "255,230,0", "width": "0.7"}),
}


def main(zone: str, dalles: Path) -> None:
    sortie = RACINE / "build" / "apercus" / zone
    sortie.mkdir(parents=True, exist_ok=True)
    maitre = RACINE / "maitres" / zone / "maitre.gpkg"
    assert maitre.is_file(), f"maître absent : {maitre}"

    QgsApplication.setPrefixPath(str(Path(sys.executable).parents[1] / "apps" / "qgis-ltr"), True)
    application = QgsApplication([], False)   # sans interface
    application.initQgis()
    projet = QgsProject.instance()

    # Dalles de l'IGN en Lambert-93 (EPSG:2154), calées par leur fichier .jgw.
    images = sorted(str(p) for p in dalles.glob("*.jpg"))
    assert images, f"aucune dalle dans {dalles}"
    gdal.BuildVRT(str(sortie / "ortho.vrt"), images, outputSRS="EPSG:2154")
    ortho = QgsRasterLayer(str(sortie / "ortho.vrt"), "BD ORTHO 20 cm (IGN)")
    assert ortho.isValid(), "orthophoto illisible"
    projet.addMapLayer(ortho)

    tout = QgsVectorLayer(str(maitre), "", "ogr")   # gardé en variable : son fournisseur disparaît avec lui
    couches = [c.split("!!::!!")[1] for c in tout.dataProvider().subLayers()]
    for nom in sorted(couches, key=lambda n: (n[-1] != "A", n)):   # surfaces dessous, lignes et points dessus
        couche = QgsVectorLayer(f"{maitre}|layername={nom}", nom, "ogr")
        if not couche.isValid() or not couche.isSpatial() or couche.featureCount() == 0:
            continue
        if nom in STYLES:
            couche.setRenderer(QgsSingleSymbolRenderer(STYLES[nom].clone()))
        projet.addMapLayer(couche)
        projet.setCrs(couche.crs())   # Lambert Manche, celui du maître

    # Édition topologique et accrochage aux sommets de toutes les couches : les limites communes gardent leurs sommets (§ 7.6.3).
    accrochage = projet.snappingConfig()
    accrochage.setEnabled(True)
    accrochage.setMode(Qgis.SnappingMode.AllLayers)
    accrochage.setTypeFlag(Qgis.SnappingTypes(Qgis.SnappingType.Vertex | Qgis.SnappingType.Segment))
    accrochage.setTolerance(12)
    accrochage.setUnits(Qgis.MapToolUnit.Pixels)
    projet.setSnappingConfig(accrochage)
    projet.setTopologicalEditing(True)

    assert projet.crs().isValid() and projet.crs() != QgsCoordinateReferenceSystem("EPSG:2154"), "plan du projet"
    fichier = sortie / f"relecture_{zone}.qgz"
    assert projet.write(str(fichier)), "projet non écrit"
    print(f"{fichier} : {len(projet.mapLayers())} couches, plan « {projet.crs().description() or 'Lambert Manche'} »", flush=True)
    os._exit(0)   # exitQgis() plante à la sortie sous Windows (violation d'accès, QGIS 3.44.15) : le projet est écrit, on sort net


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
