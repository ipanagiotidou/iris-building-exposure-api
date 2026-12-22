from sqlalchemy import text
from sqlalchemy.orm import Session


# PostGIS: both matches and candidates 
def generate_candidates(
        db: Session,
        source_dataset_a: str,
        source_dataset_b: str,
        ) -> int:

    """
    AIM: GENERATE CANDIDATE source-generic pairs.

    NOTE: one building can overlap multiple buildings in the other dataset. And vice versa. Don't force a one-to-one relationship.
    NOTE: FULL JOIN --> is not the solution for unmatched buildings. 
          Choose INNER JOIN alternatively. Why? Becaue this query has one responsibility. To find pairs that SATISFY A SPATIAL RELATIONSHIP. 
          A FULL JOIN will introduce rows where one side is NULL, which aren't candidate pairs and complicate your metric calculations. 
          I would handle UNMATCHED buildings as a SEPERATE STEP.

    RETURN: PRODUCES ONE ROW PER MATCHING PAIR (a, b)

    SQL: 
    - WITH clause defines a temporary result that can be used within a query


    """

    # INDEX FOR BETTER PERFRORMANCE.

    sql_query = text("""
        SELECT
            a.id AS source_record_a_id, -- database ids
            b.id AS source_record_b_id  -- database ids

        FROM building_source_records AS a

        INNER JOIN building_source_records AS b        -- equal to JOIN
        ON ST_Intersects(a.source_geom, b.source_geom) -- returns if there is intersection, not distance or area. no need for transf

        WHERE
            a.source_dataset = :source_dataset_a       -- SQL condition that compares a column with a parameter
            AND b.source_dataset = :source_dataset_b;  -- SQL condition that compares a column with a parameter    
    """)

    # WITH candidates AS (temporary result): creates something like...
    """ [{'osm_db_id': 1, 'bag_db_id': 1086, 'intersection_area_m2': 2858.3462500725964, 'osm_area_m2': 2858.7582824350866, 'bag_area_m2': 2858.7464188594977, 'centroid_distance_m': 0.002836518686952818},
      {'osm_db_id': 2, 'bag_db_id': 499, 'intersection_area_m2': 0.66649169711007, 'osm_area_m2': 2808.4664505405894, 'bag_area_m2': 213.86569388145136, 'centroid_distance_m': 35.51465309591829},
      {'osm_db_id': 2, 'bag_db_id': 902, 'intersection_area_m2': 2807.059288746372, 'osm_area_m2': 2808.4664505405894, 'bag_area_m2': 2807.408029189145, 'centroid_distance_m': 0.00928699453896358},
      {'osm_db_id': 2, 'bag_db_id': 1170, 'intersection_area_m2': 0.02655041097794062, 'osm_area_m2': 2808.4664505405894, 'bag_area_m2': 1110.8414234753263, 'centroid_distance_m': 52.642304046342296}]    
      """
    

    # This executes your SQL query and returns a SQLAlchemy Result object.
    result = db.execute(
        query = sql_query,
        # To parameterize a query, pass the values separately from the SQL string using the execute method.
        params = {
            "source_dataset_a": source_dataset_a,
            "source_dataset_b": source_dataset_b,
        }
    )           # CursorResult Object: (db) connection execute returns a CURSOR (a structure that allows us to traverse a result)


    # the result object contains the rows returned by PostgreSQL.
    # 1) mappings() tells SQLAlchemy that you want to access each row by its column name rather than by its position.
    # With .mappings(), each row behaves like a dictionary (mapping-like rows)
    # Σκέψου όλο τον πίνακα που προκύπτει, και κάθε γραμμή του ως dictionary 
    # 2) all()  retrieves all remaining rows and puts them into a list.
    return result.mappings().all()

