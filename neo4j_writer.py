from neo4j import GraphDatabase
import os

class Neo4jWriter:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            auth=(
                os.getenv("NEO4J_USERNAME", "neo4j"),
                os.getenv("NEO4J_PASSWORD", "12345678")
            )
        )

    def close(self):
        self.driver.close()

    def clear_db(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    def insert_chunk_with_entities(self, doc_name, chunk_id, text, entities):
        with self.driver.session() as session:
            session.run("""
                MERGE (d:Document {name: $doc})
                MERGE (c:Chunk {id: $cid})
                SET c.text = $text
                MERGE (d)-[:HAS_CHUNK]->(c)

                WITH c
                UNWIND $entities AS ent
                MERGE (e:Entity {name: ent})
                MERGE (c)-[:MENTIONS]->(e)
            """, doc=doc_name, cid=chunk_id, text=text, entities=entities)