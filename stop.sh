#!/bin/bash

# 색상 정의 (터미널을 예쁘게 만들기 위해! ✨)
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

echo -e "${RED}==============================================${NC}"
echo -e "${YELLOW}   🛑 AnnualShiftWork 종료 마법사 🛑   ${NC}"
echo -e "${RED}==============================================${NC}"
echo -e "어떻게 종료할까요? (｡•́︿•̀｡)"
echo ""
echo -e "  ${RED}1)${NC} Docker Compose 중지 (Docker Compose Down)"
echo -e "  ${RED}2)${NC} 로컬 프로세스 강제 종료 (Local Process Kill)"
echo -e "  ${GREEN}3)${NC} 종료"
echo ""
read -p "번호를 입력해 주세요: " choice

case $choice in
  1)
    echo -e "\n${BLUE}🐳 Docker Compose를 중지하고 컨테이너를 정리합니다...${NC}"
    docker-compose down
    echo -e "\n${GREEN}✅ Docker가 깔끔하게 정리되었어요! (◕‿◕)★${NC}"
    ;;
  2)
    echo -e "\n${YELLOW}💻 로컬에서 실행 중인 프로세스를 찾아 종료합니다...${NC}"
    
    # Backend (Uvicorn) 찾아서 종료
    echo -e "Searching for uvicorn..."
    PID_BACKEND=$(pgrep -f uvicorn)
    if [ -z "$PID_BACKEND" ]; then
      echo -e "  ${RED}❌ 실행 중인 uvicorn 프로세스를 찾을 수 없어요!${NC}"
    else
      echo -e "  ${GREEN}Found backend PID: $PID_BACKEND. Killing...${NC}"
      kill -9 $PID_BACKEND
    fi

    # Frontend (Vite/Node) 찾아서 종료
    echo -e "\nSearching for vite (frontend)..."
    PID_FRONTEND=$(pgrep -f vite)
    if [ -z "$PID_FRONTEND" ]; then
      echo -e "  ${RED}❌ 실행 중인 vite 프로세스를 찾을 수 없어요!${NC}"
    else
      echo -e "  ${GREEN}Found frontend PID: $PID_FRONTEND. Killing...${NC}"
      kill -9 $PID_FRONTEND
    fi

    echo -e "\n${GREEN}✅ 로컬 프로세스 정리가 완료되었어요! ♪${NC}"
    ;;
  3)
    echo -e "\n${GREEN}안녕히 가세요~! 다음에 또 만나요! (◕‿◕)${NC}"
    exit 0
    ;;
  *)
    echo -e "\n${RED}❌ 잘못된 번호예요! 다시 실행해 주세요. (｡•́︿•̀｡)${NC}"
    exit 1
    ;;
esac
