from graphviz import Digraph

# Create a new directed graph
dot = Digraph()

# Define nodes
dot.node('q0', 'q0', shape='circle')
dot.node('q1', 'q1', shape='circle')
dot.node('q2', 'q2', shape='circle')
dot.node('q3', 'q3', shape='circle')
dot.node('q4', 'q4', shape='doublecircle')  # Trap state

# Define edges
dot.edge('q0', 'q0', label='1')
dot.edge('q0', 'q1', label='0')
dot.edge('q1', 'q0', label='1')
dot.edge('q1', 'q2', label='0')
dot.edge('q2', 'q2', label='0')
dot.edge('q2', 'q3', label='1')
dot.edge('q3', 'q0', label='1')
dot.edge('q3', 'q4', label='0')
dot.edge('q4', 'q4', label='0,1')

# Set initial state indicator
dot.edge('', 'q0')

# Save and render the graph
dot.render('ndfa_no_0010', format='png', cleanup=True)

# View the graph
dot.view()
