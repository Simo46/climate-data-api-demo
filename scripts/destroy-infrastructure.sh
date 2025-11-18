#!/bin/bash
set -e

# Colori output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # Nessun Colore

echo -e "${RED}========================================${NC}"
echo -e "${RED} Distruzione dell'infrastruttura AWS ${NC}"
echo -e "${RED}========================================${NC}\n"

echo -e "${YELLOW} WARNING: Questo distruggerà:${NC}"
echo -e "  - 2 istanze EC2 (API + ML)"
echo -e "  - Tutti i dati in PostgreSQL"
echo -e "  - Modello ML allenato"
echo -e "  - VPC, subnet, security groups rimarranno\n"

read -p "Sei sicuro di voler continuare? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo -e "${GREEN}Operazione annullata. Nessuna modifica effettuata.${NC}"
    exit 0
fi

echo -e "\n${YELLOW}[1/2] Avvio del container Terraform...${NC}"
cd infrastructure/terraform
docker compose --profile tools up -d terraform

echo -e "${YELLOW}[2/2] Distruzione dell'infrastruttura...${NC}"
docker compose exec -T terraform terraform destroy -auto-approve

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN} Infrastruttura distrutta!${NC}"
echo -e "${GREEN}========================================${NC}\n"
