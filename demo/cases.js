const cases = [
  {
    "name": "Mira",
    "role": "Data analyst",
    "cv": "Built Python dashboards for a transit project.",
    "job": "Required SQL and Python.",
    "profile": "Researcher specializing in SQL evaluation.",
    "cards": [
      {
        "skill": "SQL",
        "angle": "Evaluation",
        "rubric": "Specify a baseline, a metric and a possible confounder.",
        "root": {
          "question": "Imagine a reviewer challenges your results. How would you tackle a first assignment using SQL?",
          "choices": [
            {
              "answer": "I would try SQL first.",
              "action": "clarify",
              "feedback": "Give a specific example and explain your decision.",
              "child": {
                "question": "Can you describe one concrete step involving SQL and why you took it?",
                "choices": [
                  {
                    "answer": "I would start with a small reporting prototype using SQL because it lets us compare options before committing.",
                    "action": "probe",
                    "feedback": "Explore the evaluation perspective in more detail.",
                    "child": {
                      "question": "How would you test the result against a baseline?",
                      "choices": [
                        {
                          "answer": "I tested the SQL change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
                          "action": "advance",
                          "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources. Revisit this point after the round.",
                          "child": null
                        }
                      ]
                    }
                  },
                  {
                    "answer": "I tested the SQL change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I would start with a small reporting prototype using SQL because it lets us compare options before committing.",
              "action": "probe",
              "feedback": "Explore the evaluation perspective in more detail.",
              "child": {
                "question": "How would you test the result against a baseline?",
                "choices": [
                  {
                    "answer": "I would try SQL first.",
                    "action": "advance",
                    "feedback": "Explore the evaluation perspective in more detail. Revisit this point after the round.",
                    "child": null
                  },
                  {
                    "answer": "I tested the SQL change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I tested the SQL change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
              "action": "advance",
              "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
              "child": null
            }
          ]
        }
      },
      {
        "skill": "Python",
        "angle": "Evaluation",
        "rubric": "Specify a baseline, a metric and a possible confounder.",
        "root": {
          "question": "Imagine a reviewer challenges your results. Walk me through a decision involving Python.",
          "choices": [
            {
              "answer": "I tested the Python change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
              "action": "advance",
              "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
              "child": null
            },
            {
              "answer": "I would start with a small reporting prototype using Python because it lets us compare options before committing.",
              "action": "probe",
              "feedback": "Explore the evaluation perspective in more detail.",
              "child": {
                "question": "How would you test the result against a baseline?",
                "choices": [
                  {
                    "answer": "I tested the Python change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  },
                  {
                    "answer": "I would try Python first.",
                    "action": "advance",
                    "feedback": "Explore the evaluation perspective in more detail. Revisit this point after the round.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I would try Python first.",
              "action": "clarify",
              "feedback": "Give a specific example and explain your decision.",
              "child": {
                "question": "Can you describe one concrete step involving Python and why you took it?",
                "choices": [
                  {
                    "answer": "I tested the Python change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  },
                  {
                    "answer": "I would start with a small reporting prototype using Python because it lets us compare options before committing.",
                    "action": "probe",
                    "feedback": "Explore the evaluation perspective in more detail.",
                    "child": {
                      "question": "How would you test the result against a baseline?",
                      "choices": [
                        {
                          "answer": "I tested the Python change against a baseline of 100 reports because totals must match. I verified every result before rollout.",
                          "action": "advance",
                          "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources. Revisit this point after the round.",
                          "child": null
                        }
                      ]
                    }
                  }
                ]
              }
            }
          ]
        }
      }
    ],
    "study": [
      {
        "topic": "SQL",
        "reason": "required \u00b7 no CV evidence \u00b7 interviewer overlap \u00b7 Evaluation",
        "url": "https://www.postgresql.org/docs/current/tutorial-sql.html",
        "exercise": "Join orders to customers and explain how you handle missing orders.",
        "review": "How would you test the result against a baseline?",
        "rubric": "Specify a baseline, a metric and a possible confounder.",
        "minutes": 20,
        "reading": 6,
        "rehearsal": 5
      },
      {
        "topic": "Python",
        "reason": "required \u00b7 project \u00b7 Evaluation",
        "url": "https://docs.python.org/3/tutorial/",
        "exercise": "Write a generator that processes a file in bounded memory.",
        "review": "How would you test the result against a baseline?",
        "rubric": "Specify a baseline, a metric and a possible confounder.",
        "minutes": 20,
        "reading": 6,
        "rehearsal": 5
      }
    ]
  },
  {
    "name": "Alex",
    "role": "Platform engineer",
    "cv": "Deployed Docker images for a ticketing service.",
    "job": "Required Kubernetes and Docker.",
    "profile": "Reliability engineer working on Kubernetes monitoring.",
    "cards": [
      {
        "skill": "Kubernetes",
        "angle": "Reliability",
        "rubric": "Name a failure signal, a threshold and a recovery step.",
        "root": {
          "question": "Consider a production outage. How would you tackle a first assignment using Kubernetes?",
          "choices": [
            {
              "answer": "I would try Kubernetes first.",
              "action": "clarify",
              "feedback": "Give a specific example and explain your decision.",
              "child": {
                "question": "Can you describe one concrete step involving Kubernetes and why you took it?",
                "choices": [
                  {
                    "answer": "I would start with a small deployment prototype using Kubernetes because it lets us compare options before committing.",
                    "action": "probe",
                    "feedback": "Explore the reliability perspective in more detail.",
                    "child": {
                      "question": "How would you detect a failure and recover safely?",
                      "choices": [
                        {
                          "answer": "I staged the Kubernetes change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
                          "action": "advance",
                          "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources. Revisit this point after the round.",
                          "child": null
                        }
                      ]
                    }
                  },
                  {
                    "answer": "I staged the Kubernetes change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I would start with a small deployment prototype using Kubernetes because it lets us compare options before committing.",
              "action": "probe",
              "feedback": "Explore the reliability perspective in more detail.",
              "child": {
                "question": "How would you detect a failure and recover safely?",
                "choices": [
                  {
                    "answer": "I would try Kubernetes first.",
                    "action": "advance",
                    "feedback": "Explore the reliability perspective in more detail. Revisit this point after the round.",
                    "child": null
                  },
                  {
                    "answer": "I staged the Kubernetes change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I staged the Kubernetes change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
              "action": "advance",
              "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
              "child": null
            }
          ]
        }
      },
      {
        "skill": "Docker",
        "angle": "Reliability",
        "rubric": "Name a failure signal, a threshold and a recovery step.",
        "root": {
          "question": "Consider a production outage. Walk me through a decision involving Docker.",
          "choices": [
            {
              "answer": "I staged the Docker change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
              "action": "advance",
              "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
              "child": null
            },
            {
              "answer": "I would start with a small deployment prototype using Docker because it lets us compare options before committing.",
              "action": "probe",
              "feedback": "Explore the reliability perspective in more detail.",
              "child": {
                "question": "How would you detect a failure and recover safely?",
                "choices": [
                  {
                    "answer": "I staged the Docker change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  },
                  {
                    "answer": "I would try Docker first.",
                    "action": "advance",
                    "feedback": "Explore the reliability perspective in more detail. Revisit this point after the round.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I would try Docker first.",
              "action": "clarify",
              "feedback": "Give a specific example and explain your decision.",
              "child": {
                "question": "Can you describe one concrete step involving Docker and why you took it?",
                "choices": [
                  {
                    "answer": "I staged the Docker change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  },
                  {
                    "answer": "I would start with a small deployment prototype using Docker because it lets us compare options before committing.",
                    "action": "probe",
                    "feedback": "Explore the reliability perspective in more detail.",
                    "child": {
                      "question": "How would you detect a failure and recover safely?",
                      "choices": [
                        {
                          "answer": "I staged the Docker change because a failed release would interrupt bookings. I tested rollback when errors exceeded 2%.",
                          "action": "advance",
                          "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources. Revisit this point after the round.",
                          "child": null
                        }
                      ]
                    }
                  }
                ]
              }
            }
          ]
        }
      }
    ],
    "study": [
      {
        "topic": "Kubernetes",
        "reason": "required \u00b7 no CV evidence \u00b7 interviewer overlap \u00b7 Reliability",
        "url": "https://kubernetes.io/docs/tutorials/",
        "exercise": "Compare readiness and liveness probes for a slow service.",
        "review": "How would you detect a failure and recover safely?",
        "rubric": "Name a failure signal, a threshold and a recovery step.",
        "minutes": 20,
        "reading": 6,
        "rehearsal": 5
      },
      {
        "topic": "Docker",
        "reason": "required \u00b7 experience \u00b7 Reliability",
        "url": "https://docs.docker.com/get-started/",
        "exercise": "Sketch a multi-stage build and identify what stays in the final image.",
        "review": "How would you detect a failure and recover safely?",
        "rubric": "Name a failure signal, a threshold and a recovery step.",
        "minutes": 20,
        "reading": 6,
        "rehearsal": 5
      }
    ]
  },
  {
    "name": "Sam",
    "role": "ML engineer",
    "cv": "Built PyTorch models for product search.",
    "job": "Required FastAPI and PyTorch.",
    "profile": "Distributed infrastructure and FastAPI latency.",
    "cards": [
      {
        "skill": "FastAPI",
        "angle": "Scale",
        "rubric": "Estimate capacity and explain a measurable bottleneck.",
        "root": {
          "question": "Assume demand has grown tenfold. How would you tackle a first assignment using FastAPI?",
          "choices": [
            {
              "answer": "I would try FastAPI first.",
              "action": "clarify",
              "feedback": "Give a specific example and explain your decision.",
              "child": {
                "question": "Can you describe one concrete step involving FastAPI and why you took it?",
                "choices": [
                  {
                    "answer": "I would start with a small inference prototype using FastAPI because it lets us compare options before committing.",
                    "action": "probe",
                    "feedback": "Explore the scale perspective in more detail.",
                    "child": {
                      "question": "What would break first at ten times the load?",
                      "choices": [
                        {
                          "answer": "I load tested the FastAPI service because search needs low latency. I measured p95 response time at 180 ms.",
                          "action": "advance",
                          "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources. Revisit this point after the round.",
                          "child": null
                        }
                      ]
                    }
                  },
                  {
                    "answer": "I load tested the FastAPI service because search needs low latency. I measured p95 response time at 180 ms.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I would start with a small inference prototype using FastAPI because it lets us compare options before committing.",
              "action": "probe",
              "feedback": "Explore the scale perspective in more detail.",
              "child": {
                "question": "What would break first at ten times the load?",
                "choices": [
                  {
                    "answer": "I would try FastAPI first.",
                    "action": "advance",
                    "feedback": "Explore the scale perspective in more detail. Revisit this point after the round.",
                    "child": null
                  },
                  {
                    "answer": "I load tested the FastAPI service because search needs low latency. I measured p95 response time at 180 ms.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I load tested the FastAPI service because search needs low latency. I measured p95 response time at 180 ms.",
              "action": "advance",
              "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
              "child": null
            }
          ]
        }
      },
      {
        "skill": "PyTorch",
        "angle": "Scale",
        "rubric": "Estimate capacity and explain a measurable bottleneck.",
        "root": {
          "question": "Assume demand has grown tenfold. Walk me through a decision involving PyTorch.",
          "choices": [
            {
              "answer": "I load tested the PyTorch service because search needs low latency. I measured p95 response time at 180 ms.",
              "action": "advance",
              "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
              "child": null
            },
            {
              "answer": "I would start with a small inference prototype using PyTorch because it lets us compare options before committing.",
              "action": "probe",
              "feedback": "Explore the scale perspective in more detail.",
              "child": {
                "question": "What would break first at ten times the load?",
                "choices": [
                  {
                    "answer": "I load tested the PyTorch service because search needs low latency. I measured p95 response time at 180 ms.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  },
                  {
                    "answer": "I would try PyTorch first.",
                    "action": "advance",
                    "feedback": "Explore the scale perspective in more detail. Revisit this point after the round.",
                    "child": null
                  }
                ]
              }
            },
            {
              "answer": "I would try PyTorch first.",
              "action": "clarify",
              "feedback": "Give a specific example and explain your decision.",
              "child": {
                "question": "Can you describe one concrete step involving PyTorch and why you took it?",
                "choices": [
                  {
                    "answer": "I load tested the PyTorch service because search needs low latency. I measured p95 response time at 180 ms.",
                    "action": "advance",
                    "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources.",
                    "child": null
                  },
                  {
                    "answer": "I would start with a small inference prototype using PyTorch because it lets us compare options before committing.",
                    "action": "probe",
                    "feedback": "Explore the scale perspective in more detail.",
                    "child": {
                      "question": "What would break first at ten times the load?",
                      "choices": [
                        {
                          "answer": "I load tested the PyTorch service because search needs low latency. I measured p95 response time at 180 ms.",
                          "action": "advance",
                          "feedback": "You included a relevant signal and an outcome cue. Check the facts against your sources. Revisit this point after the round.",
                          "child": null
                        }
                      ]
                    }
                  }
                ]
              }
            }
          ]
        }
      }
    ],
    "study": [
      {
        "topic": "FastAPI",
        "reason": "required \u00b7 no CV evidence \u00b7 interviewer overlap \u00b7 Scale",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "exercise": "Define a typed request and test a validation failure.",
        "review": "What would break first at ten times the load?",
        "rubric": "Estimate capacity and explain a measurable bottleneck.",
        "minutes": 20,
        "reading": 6,
        "rehearsal": 5
      },
      {
        "topic": "PyTorch",
        "reason": "required \u00b7 experience \u00b7 Scale",
        "url": "https://pytorch.org/tutorials/",
        "exercise": "Compare training and evaluation behavior with dropout enabled.",
        "review": "What would break first at ten times the load?",
        "rubric": "Estimate capacity and explain a measurable bottleneck.",
        "minutes": 20,
        "reading": 6,
        "rehearsal": 5
      }
    ]
  }
];
