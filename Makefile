CXX = g++
CXXFLAGS = -std=c++17 -Wall -Wextra -pthread -O3 -Iinclude

all: master worker client

master: src/master.cpp include/protocol.h include/json.hpp
	$(CXX) $(CXXFLAGS) src/master.cpp -o master

worker: src/worker.cpp src/tasks.cpp include/tasks.h include/protocol.h include/json.hpp
	$(CXX) $(CXXFLAGS) src/worker.cpp src/tasks.cpp -o worker

client: src/client.cpp include/protocol.h include/json.hpp
	$(CXX) $(CXXFLAGS) src/client.cpp -o client

clean:
	rm -f master worker client
