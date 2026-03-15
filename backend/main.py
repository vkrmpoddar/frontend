from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI()

# 1. CORS Setup to allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

# 2. Define the data structure we expect from the frontend
class PipelineData(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

# 3. Update to POST and parse the JSON payload
@app.post('/pipelines/parse')
def parse_pipeline(pipeline: PipelineData):
    nodes = pipeline.nodes
    edges = pipeline.edges

    num_nodes = len(nodes)
    num_edges = len(edges)

    # 4. DAG Calculation using Kahn's Algorithm
    # Create an adjacency list and keep track of incoming edges (in-degree)
    adj_list = {node['id']: [] for node in nodes}
    in_degree = {node['id']: 0 for node in nodes}

    # Populate the adjacency list and in-degrees based on edges
    for edge in edges:
        source = edge['source']
        target = edge['target']
        
        # Add the target to the source's list of neighbors
        if source in adj_list and target in in_degree:
            adj_list[source].append(target)
            in_degree[target] += 1

    # Find all nodes that have NO incoming edges to start our path
    queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
    visited_count = 0

    # Process the queue
    while queue:
        current = queue.pop(0)
        visited_count += 1
        
        # Remove this node's outgoing edges from its neighbors
        for neighbor in adj_list[current]:
            in_degree[neighbor] -= 1
            # If a neighbor now has 0 incoming edges, add it to the queue
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # If the number of visited nodes equals the total nodes, there are no cycles!
    is_dag = visited_count == num_nodes

    # 5. Return the exact response format requested by the instructions
    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': is_dag
    }