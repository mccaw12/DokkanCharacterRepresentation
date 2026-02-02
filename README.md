## Project Overview
This project is a simulation and analysis framework for Dragon Ball Z Dokkan Battle. It focuses on representing 
characters and their abilities faithfully for simulation and data collection. It also serves as a platform for 
reinforcement learning experiments.

The characters and their abilities are represented in a serializable format for use in a database.

# Motivation
The complexity of Dokkan's mechanics makes it difficult to consistently reason about from a mathematical lens.

This project:
* Provide a formal representation of character behavior
* Enables automated simulation and benchmarking
* Support experimentation with learning-based agents
* Explore the application of reinforcement learning in a structured game environment

# System Architecture
Organised into 3 layers
Data Layer        → Character database, scraping, validation  
Mechanics Layer   → Effect system and domain-specific language  
Execution Layer   → Simulation engine and learning agents


# Data Pipeline
Character data is stored a JSON database and is managed through a custom database system
* Automated data scraping
* Consistency validation
* Schema enforcement

# Mechanics & Domain Specific Language
* Dokkan's mechanics are implemented as classes in effects.py using a class-based command system

Each class implements 3 methods
* run() - executes the effect
* to_dict() - converts the effect into a dictionary of serializable elements
* from_dict() - reconstructs the dictionary into a class instance

This creates a domain-specific language for describing character behavior


# Simulation & Learning
Serialized characters can be deployed into an environment that replicates Dokkan Battle mechanics for analysis.

# Lightweight Policy
A handcrafted, rule-based controller ensures legal and domain-valid character behavior. It is designed to:

* Enforce the game’s mechanics and rules
* Provide deterministic baseline behavior for testing and benchmarking
* Serve as an easy-to-understand reference for early-stage simulations

The lightweight policy maps game states to actions using explicit rules and is fast, reliable, 
and safe for validating the environment or character implementations.

# Reinforcement Learning
The simulation environment also supports Q-learning as an alternative method for controlling characters.
* Learns optimal character usage through repeated simulations
* Explores the state-action space to discover strategies beyond heuristic rules
* Adapts to the environment over time, potentially outperforming handcrafted policies

Simulations can either use the lightweight policy or be performed in bulk to establish an informed Q-learning policy.

# Project Status / Future Work
The project is currently in a minimum viable product stage. Future updates will fill out the database and add a  view to
abstract away technical details and allow intuitive use. However, its main purpose was for RL experimentation and that
will be the main focus at this time. 