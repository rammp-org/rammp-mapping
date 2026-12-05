# Mapping images. Built natively on the arm64 Jetson that runs them; CI publishes the same images.
#   make build        every image, tagged :dev
#   make nvblox       just one
REGISTRY ?= ghcr.io/rammp-org/rammp-mapping
TAG ?= dev
IMAGES := nvblox

.PHONY: build check test $(IMAGES)

build: $(IMAGES)

$(IMAGES):
	docker build -f $@/Dockerfile -t $(REGISTRY)/$@:$(TAG) .

check:
	uv run --with pyyaml python3 scripts/validate_fragment.py rammp-alternative*.yaml

test:
	uv run --with pyyaml --with pytest python -m pytest tests -q
	cd nvblox/rammp_nvblox && uv run --with numpy --with pytest python -m pytest test -q
