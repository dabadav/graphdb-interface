# %%
import os

from dotenv import load_dotenv
from SPARQLWrapper import JSON, POST, SPARQLWrapper  # or GET

load_dotenv()  # loads .env into os.environ
REPO = os.getenv("GRAPHDB_REPO")
ENDPOINT = (
    os.getenv("GRAPHDB_ENDPOINT")
    or f"https://graphdb.dev.memorise.sdu.dk/repositories/{REPO}"
)
USER = os.getenv("GRAPHDB_USER")
PASSWORD = os.getenv("GRAPHDB_PASSWORD")


def get_engine():
    engine = SPARQLWrapper(ENDPOINT)
    engine.setReturnFormat(JSON)
    engine.setCredentials(USER, PASSWORD)

    # POST + CSRF header works well behind proxies;
    engine.setMethod(POST)
    engine.addCustomHttpHeader("X-GraphDB-Check", "true")

    # Match the Workbench toggles:
    engine.addParameter("infer", "true")
    engine.addParameter("sameAs", "true")
    return engine


class GraphInterface:
    def __init__(self):
        """
        Initializes the DatabaseInterface, obtaining a database engine.
        """
        self.engine = get_engine()
        if not self.engine:
            # logger.critical("Database engine could not be obtained during DatabaseInterface initialization.")
            raise RuntimeError(
                "Database engine could not be obtained during DatabaseInterface initialization."
            )

    def fetch_document_by_concept(self, concept: str):
        """
        Fetches documents related to a specific Thesaurus concept.

        Args:
            concept (str): The concept to search for.

        Returns:
            dict: The JSON response from the SPARQL endpoint.
        """
        query = f"""
            SELECT DISTINCT ?doc
            WHERE {{
                ?bnode <http://www.w3.org/2005/11/its/rdf#taIdentRef> <https://data.niod.nl/WO2_Thesaurus/2836> .
                ?ann_snippet <http://persistence.uni-leipzig.org/nlp2rdf/ontologies/nif-core#annotationUnit> ?bnode .
                ?ann_snippet <http://persistence.uni-leipzig.org/nlp2rdf/ontologies/nif-core#referenceContext> ?ann .
                ?ann <http://purl.org/dc/terms/isPartOf> ?doc
            }}
        """

        return self._query(query)["results"]["bindings"]

    def _query(self, query: str):
        """
        Executes a SPARQL query against the GraphDB endpoint.

        Args:
            query (str): The SPARQL query string.

        Returns:
            dict: The JSON response from the SPARQL endpoint.
        """
        self.engine.setQuery(query)
        try:
            response = self.engine.query().convert()
            return response
        except Exception as e:
            # logger.error(f"SPARQL query failed: {e}")
            raise RuntimeError(f"SPARQL query failed: {e}")
