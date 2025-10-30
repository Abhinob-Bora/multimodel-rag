PHASE?=0
PY?=python

pre:
	$(PY) hooks/pre_phase.py --phase $(PHASE)

test_json=reports/.last_test.json
test:
	-mkdir -p reports
	-$(PY) hooks/test_runner.py > $(test_json) ; exit 0

post:
	$(PY) hooks/post_phase.py --tests-output-json $(test_json) --next-phase $$(( $(PHASE) + 1 ))

phase:
	make pre PHASE=$(PHASE) && make test && make post PHASE=$(PHASE)
