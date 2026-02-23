# Makefile für Proxmox HA Cluster Setup
# Verwendung: make <target>

.PHONY: help ping check setup verify test clean status corosync nodes lint all

# Ansible-Variablen
INVENTORY  := ./ansible/inventory/inventory.ini
ANSIBLE_DIR := ./ansible
ANSIBLE    := ansible-playbook -i $(INVENTORY)

# Hilfe anzeigen (Standard)
help:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║         Proxmox HA Cluster - Make Commands                ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "📋 Verfügbare Befehle:"
	@echo ""
	@echo "  make help       - Diese Hilfe anzeigen"
	@echo "  make ping       - Verbindung zu allen Nodes testen"
	@echo "  make check      - Dry-Run des gesamten Setups"
	@echo "  make setup      - Vollständiges Cluster-Setup (ECHT!)"
	@echo "  make status     - Cluster-Status auf allen Nodes anzeigen"
	@echo "  make corosync   - Corosync-Status auf allen Nodes"
	@echo "  make nodes      - Node-Liste anzeigen"
	@echo "  make clean      - Temporäre Dateien löschen"
	@echo "  make lint       - Ansible-Lint auf alle Playbooks ausführen"
	@echo ""
	@echo "🚀 Typischer Workflow:"
	@echo "  1. make ping     (Verbindung testen)"
	@echo "  2. make check    (Dry-Run)"
	@echo "  3. make setup    (Cluster erstellen)"
	@echo "  4. make status   (Status prüfen)"
	@echo ""
	@echo "📦 Einzelne Komponenten deployen:"
	@echo "  ansible-playbook -i $(INVENTORY) ansible/postgres-cluster.yml"
	@echo "  ansible-playbook -i $(INVENTORY) ansible/create-rabbit-mq.yml"
	@echo "  ansible-playbook -i $(INVENTORY) ansible/setup-webapp.yml"
	@echo "  ansible-playbook -i $(INVENTORY) ansible/deploy-monitoring-full.yml"
	@echo ""

# Verbindungstest zu allen Nodes
ping:
	@echo "🔌 Teste Verbindung zu allen Nodes..."
	ansible -i $(INVENTORY) all -m ping

# Dry-Run des gesamten Setups
check:
	@echo "🧪 Dry-Run: Vollständiges Setup (keine Änderungen)"
	$(ANSIBLE) $(ANSIBLE_DIR)/Setup-HA-from-Inventory.yml --check

# Vollständiges Cluster-Setup
setup:
	@echo "🚀 Starte vollständiges HA-Cluster-Setup..."
	@echo "⚠️  Dies führt echte Änderungen durch!"
	@read -p "Fortfahren? (yes/no): " confirm; \
	if [ "$$confirm" = "yes" ]; then \
		$(ANSIBLE) $(ANSIBLE_DIR)/Setup-HA-from-Inventory.yml --ask-vault-pass; \
	else \
		echo "Abgebrochen."; \
	fi

# Cluster-Status anzeigen
status:
	@echo "📊 Cluster-Status auf allen Nodes:"
	ansible -i $(INVENTORY) proxmox_cluster -a "pvecm status" -b

# Corosync-Status
corosync:
	@echo "🔄 Corosync-Status auf allen Nodes:"
	ansible -i $(INVENTORY) proxmox_cluster -a "corosync-cfgtool -s" -b

# Node-Liste anzeigen
nodes:
	@echo "📋 Node-Liste:"
	ansible -i $(INVENTORY) pve1 -a "pvecm nodes" -b

# Temporäre Dateien löschen
clean:
	@echo "🧹 Lösche temporäre Dateien..."
	@find . -type f -name "*.retry" -delete
	@find . -type f -name "*.log" -delete
	@find . -type f -name "*:Zone.Identifier" -delete
	@rm -rf /tmp/ansible-ssh-*
	@rm -rf /tmp/ansible_facts
	@echo "✅ Fertig!"

# Ansible-Lint ausführen
lint:
	@echo "🧹 Linte alle Ansible-Playbooks und Rollen..."
	cd $(ANSIBLE_DIR) && ansible-lint --fix

# Kompletter Workflow
all: ping check setup status
	@echo "✅ Kompletter Workflow abgeschlossen!"
