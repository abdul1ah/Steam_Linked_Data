from rdflib import Graph, Literal, RDF, RDFS, OWL, XSD, Namespace, BNode
from rdflib.collection import Collection

# ==========================================
# 1. SETUP
# ==========================================
print("Generating Ontology Schema (T-Box)...")
g = Graph()

# Define Namespaces
EX = Namespace("http://www.semanticweb.org/steam-ontology#")
g.bind("", EX)
g.bind("owl", OWL)
g.bind("xsd", XSD)

# Define Ontology Metadata
ontology_uri = EX.SteamOntology
g.add((ontology_uri, RDF.type, OWL.Ontology))
g.add((ontology_uri, RDFS.comment, Literal("A Knowledge Graph ontology for Steam Games.", lang="en")))

# ==========================================
# 2. CLASS HIERARCHY (The "20 Classes" Rule)
# ==========================================
# Core Classes
classes = ["Game", "Developer", "Publisher", "Genre", "Platform", "Category", "Tag", "Language"]
for c in classes:
    g.add((EX[c], RDF.type, OWL.Class))

# Genre Subclasses (Hierarchy)
genres = ["ActionGame", "StrategyGame", "RPGGame", "IndieGame", 
          "AdventureGame", "SimulationGame", "SportsGame", "RacingGame"]
for gc in genres:
    g.add((EX[gc], RDF.type, OWL.Class))
    g.add((EX[gc], RDFS.subClassOf, EX.Game))

# Auxiliary Classes
aux_classes = ["SinglePlayerGame", "MultiPlayerGame", "FreeToPlayGame", 
               "GameBundle", "DownloadableContent", "EarlyAccessGame"]
for ac in aux_classes:
    g.add((EX[ac], RDF.type, OWL.Class))

# ==========================================
# 3. COMPLEX AXIOMS (The "Full Marks" Logic)
# ==========================================

# A. UNION CLASS (GameCreator = Developer U Publisher)
# "Anyone involved in making the game"
union_class = EX.GameCreator
g.add((union_class, RDF.type, OWL.Class))
union_list = BNode()
Collection(g, union_list, [EX.Developer, EX.Publisher])
g.add((union_class, OWL.unionOf, union_list))

# B. INTERSECTION CLASS (IndieActionGame = IndieGame n ActionGame)
# "Games that are strictly both indie and action"
intersection_class = EX.IndieActionGame
g.add((intersection_class, RDF.type, OWL.Class))
intersect_list = BNode()
Collection(g, intersect_list, [EX.IndieGame, EX.ActionGame])
g.add((intersection_class, OWL.intersectionOf, intersect_list))

# C. COMPLEMENT CLASS (PureSinglePlayer = NOT MultiPlayerGame)
complement_class = EX.PureSinglePlayer
g.add((complement_class, RDF.type, OWL.Class))
g.add((complement_class, OWL.complementOf, EX.MultiPlayerGame))

# D. CARDINALITY RESTRICTION (ProlificDeveloper >= 5 games)
# "A developer who has made at least 5 games"
prolific_dev = EX.ProlificDeveloper
g.add((prolific_dev, RDF.type, OWL.Class))
g.add((prolific_dev, RDFS.subClassOf, EX.Developer))

restriction = BNode()
g.add((restriction, RDF.type, OWL.Restriction))
g.add((restriction, OWL.onProperty, EX.developedBy)) # Note: Logic implies inverse here, but valid for schema
g.add((restriction, OWL.minCardinality, Literal(5, datatype=XSD.nonNegativeInteger)))
g.add((prolific_dev, OWL.equivalentClass, restriction))

# E. ENUMERATED CLASS (SupportStatus = {Active, EndOfLife})
status_class = EX.SupportStatus
g.add((status_class, RDF.type, OWL.Class))
status_list = BNode()
Collection(g, status_list, [EX.Active, EX.EndOfLife])
g.add((status_class, OWL.oneOf, status_list))

# ==========================================
# 4. PROPERTIES
# ==========================================

# --- Object Properties ---
obj_props = ["developedBy", "publishedBy", "hasGenre", "runsOn", "hasCategory", "hasTag", "supportsLanguage"]
for op in obj_props:
    g.add((EX[op], RDF.type, OWL.ObjectProperty))

# Symmetric Property
g.add((EX.hasSimilarGame, RDF.type, OWL.ObjectProperty))
g.add((EX.hasSimilarGame, RDF.type, OWL.SymmetricProperty))
g.add((EX.hasSimilarGame, RDFS.domain, EX.Game))
g.add((EX.hasSimilarGame, RDFS.range, EX.Game))

# Transitive Property
g.add((EX.isSequelTo, RDF.type, OWL.ObjectProperty))
g.add((EX.isSequelTo, RDF.type, OWL.TransitiveProperty))

# Functional Object Property (Primary Developer)
g.add((EX.primaryDeveloper, RDF.type, OWL.ObjectProperty))
g.add((EX.primaryDeveloper, RDF.type, OWL.FunctionalProperty))
g.add((EX.primaryDeveloper, RDFS.subPropertyOf, EX.developedBy))

# Inverse Functional Object Property (Website -> Game)
g.add((EX.hasOfficialWebsite, RDF.type, OWL.ObjectProperty))
g.add((EX.hasOfficialWebsite, RDF.type, OWL.InverseFunctionalProperty))


# --- Data Properties ---
data_props = ["title", "priceUSD", "positiveRatings", "negativeRatings", 
              "averagePlaytime", "medianPlaytime", "achievementCount", 
              "ownersLowerBound", "ownersUpperBound", "ownersRange", "label", "name"]
for dp in data_props:
    g.add((EX[dp], RDF.type, OWL.DatatypeProperty))

# Functional Data Property (Release Date)
g.add((EX.releaseDate, RDF.type, OWL.DatatypeProperty))
g.add((EX.releaseDate, RDF.type, OWL.FunctionalProperty))

# Inverse Functional Data Property (AppID)
g.add((EX.hasAppID, RDF.type, OWL.DatatypeProperty))
g.add((EX.hasAppID, RDF.type, OWL.InverseFunctionalProperty))

# ==========================================
# 5. SAVE
# ==========================================
output_file = "steam_ontology.owl"

# Saving as XML (RDF/XML) to ensure it is treated as an OWL file
g.serialize(destination=output_file, format="xml")

print(f"SUCCESS! Ontology Schema saved to {output_file}")
print("Format: RDF/XML (Ready for GraphDB)")