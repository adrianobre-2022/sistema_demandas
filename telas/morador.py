import streamlit as st
import pandas as pd
import time
import random
from core.database import obter_pegada_digital


def renderizar(supabase):
    col_nav1, col_nav2 = st.columns(2)
    with col_nav1:
        if st.button("🏠 Página Inicial", key="nav_home_v_original_v", use_container_width=True):
            st.session_state.tela_atual = "home"
            st.rerun()
    with col_nav2:
        if st.session_state.aba_consumidor != "menu_triagem":
            if st.button("🗂️ Mudar Categoria", key="nav_cat_v_original_v", use_container_width=True):
                st.session_state.aba_consumidor = "menu_triagem"
                st.rerun()

    st.markdown("<h1 style='text-align: center; font-weight: 900; margin-bottom: 0px;'>🔍 Sistema de Demandas</h1>",
                unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 16px; font-style: italic; color: #aaaaaa; margin-top: 5px; margin-bottom: 25px;'>O termômetro de carências da região.</p>", unsafe_allow_html=True)

    if st.session_state.aba_consumidor == "menu_triagem":
        st.write("Escolha tipo de falta:")
        if st.button("📦 PRODUTO OU MARCA EM FALTA?", use_container_width=True, key="tri_prod_v"):
            st.session_state.aba_consumidor = "produto"
            st.rerun()
        if st.button("🏪 NOVO COMÉRCIO OU SERVIÇO LOCAL?", use_container_width=True, key="tri_serv_v"):
            st.session_state.aba_consumidor = "servico"
            st.rerun()
        if st.button("🏛️ INFRAESTRUTURA OU ZELADORIA PÚBLICA?", use_container_width=True, key="tri_infra_v"):
            st.session_state.aba_consumidor = "infra"
            st.rerun()

        st.write("")
        st.markdown("### 🏆 Impactos Recentes no Bairro")
        try:
            resolvidos = supabase.table("relatos_escassez").select("item_solicitado, sub_segmento, locais_destino(nome_exibicao, regiao_cidade)").eq(
                "status", "Atendido").limit(50).execute()

            if resolvidos.data:
                lista_impactos = []
                for item in resolvidos.data:
                    if item.get("locais_destino"):
                        item_limpo_vitrine = str(item["item_solicitado"]).rstrip(
                            " 0123456789").strip().title()
                        lista_impactos.append({
                            "item": item_limpo_vitrine,
                            "nicho": str(item.get("sub_segmento", "Geral")).strip().lower(),
                            "local": item["locais_destino"]["nome_exibicao"].strip().title(),
                            "cidade_exibicao": item["locais_destino"]["regiao_cidade"].strip()
                        })

                random.shuffle(lista_impactos)
                exibicao_final = lista_impactos[:15]
                df_imp = pd.DataFrame(exibicao_final)

                st.markdown("""
                    <style>
                    [data-testid="stVerticalBlock"] > div:has(div.box-rolagem-computador) {
                        max-height: 240px !important;
                        overflow-y: scroll !important;
                    }
                    </style>
                """, unsafe_allow_html=True)

                with st.container(height=240, border=False):
                    st.markdown(
                        "<div class='box-rolagem-computador'></div>", unsafe_allow_html=True)

                    for _, l_imp in df_imp.iterrows():
                        n_nicho = l_imp['nicho']

                        if "supermercado" in n_nicho or "mercado" in n_nicho or "varejo" in n_nicho:
                            icone, acao = "🛒 Varejo Alimentar:", "repôs o estoque de"
                        elif "saude" in n_nicho or "saúde" in n_nicho or "farmacia" in n_nicho:
                            icone, acao = "🩺 Saúde e Bem-Estar:", "trouxe o item de"
                        elif "pet" in n_nicho or "petshop" in n_nicho or "animal" in n_nicho:
                            icone, acao = "🐶 Setor Animal/Pet:", "disponibilizou o item"
                        elif "beleza" in n_nicho or "estetica" in n_nicho or "salão" in n_nicho:
                            icone, acao = "💈 Beleza e Estética:", "ativou o atendimento de"
                        elif "serviço" in n_nicho or "services" in n_nicho:
                            icone, acao = "🏪 Serviços Locais:", "trouxe o serviço de"
                        elif "infra" in n_nicho or "zeladoria" in n_nicho or "público" in n_nicho:
                            icone, acao = "🏛️ Zeladoria Pública:", "resolveu o problema de"
                        else:
                            icone, acao = "✨ Conquista Local:", "disponibilizou o item"

                        st.markdown(
                            f"<div style='background-color: #1A1A1A; padding: 0.6rem 1rem; border-radius: 8px; border-left: 4px solid #00803B; margin-bottom: 8px;'><span style='font-size: 13px; color: #aaaaaa; font-weight: 500;'>✅ <b>{icone}</b> {l_imp['local']} ({l_imp['cidade_exibicao']}) {acao} <b>{l_imp['item']}</b>!</span></div>", unsafe_allow_html=True)
            else:
                st.write(
                    "ℹ️ Nenhuma benfeitoria recente registrada no banco de dados.")
        except:
            st.write("⚠️ Erro de sincronização com o painel de impactos.")
    elif st.session_state.aba_consumidor in ["produto", "servico", "infra"]:
        aba = st.session_state.aba_consumidor
        if aba == "produto":
            texto_feedback = "Produto ou marca que falta?"
            l_i, p_i = "Qual produto ou marca falta? *", "Ex: Leite condensado marca X..."
            l_l, p_l = "Em qual estabelecimento? *", "Ex: Nome do mercado..."
            l_c, t_e = "Deixar contato, caso reponham? (Opcional)", "Produto / Marca"
        elif aba == "servico":
            texto_feedback = "Novo comércio ou serviço local?"
            l_i, p_i = "Qual comércio falta no bairro? *", "Ex: Sapataria, lavanderia..."
            l_l, p_l = "Em qual rua ou ponto? *", "Ex: Avenida Principal..."
            l_c, t_e = "Deixar contato, caso reponham? (Opcional)", "Serviço Local / Novo Estabelecimento"
        elif aba == "infra":
            texto_feedback = "Infraestrutura ou zeladoria pública?"
            l_i, p_i = "Qual problema de infraestrutura pública? *", "Ex: Falha na iluminação..."
            l_l, p_l = "Qual o ponto de referência? *", "Ex: Posto de saúde do bairro Y..."
            l_c, t_e = "Deixar contato, caso reponham? (Opcional)", "Serviço Público / Infraestrutura"

        st.markdown(
            f"<p style='font-size: 13px; color: #888888; text-align: left; margin-bottom: -10px; font-weight: 500; padding-left: 2px;'>📋 {texto_feedback}</p>",
            unsafe_allow_html=True
        )

        st.write("")
        with st.form(key="formulario_dinamico_consumidor", clear_on_submit=False):
            regiao_final = st.text_input(
                label="📍 Região/Cidade da falta: *", placeholder="Ex: São Paulo/SP - Centro")
            item_solicitado = st.text_input(
                label=l_i, placeholder=p_i, key="input_item")
            local_ocorrencia = st.text_input(
                label=l_l, placeholder=p_l, key="input_local")
            contato_usuario = st.text_input(
                label=l_c, placeholder="Insira seu WhatsApp ou e-mail, caso informem reposição.", key="input_contato")
            observacao_usuario = None
            with st.expander("➕ Adicionar mais detalhes e observações (Opcional)"):
                observacao_usuario = st.text_area(
                    label="Detalhes adicionais:", placeholder="Ex: Detalhe o ocorrido aqui...", key="input_obs")
            botao_enviar = st.form_submit_button(
                "🔍 SINALIZAR ESTA FALTA", use_container_width=True)

        if botao_enviar:
            palavras_bloqueadas = [
                "porra", "caralho", "puta", "merda", "buceta", "pinto", "rola", "cu",
                "viado", "arrombado", "fdp", "corno", "otario", "idiota", "lixo",
                "porn", "sexo", "xxx", "teste", "asdf", "1234"
            ]
            texto_completo_check = f"{item_solicitado} {local_ocorrencia} {observacao_usuario or ''}".lower(
            )
            contem_ofensa = any(p in texto_completo_check.split() or (
                len(p) > 3 and p in texto_completo_check) for p in palavras_bloqueadas)

            if not regiao_final or regiao_final.strip() == "":
                st.error(
                    "⚠️ O campo '📍 Região/Cidade da falta:' é obrigatório para registrar a carência.")
            elif not item_solicitado or not local_ocorrencia:
                st.error(
                    "⚠️ Por favor, preencha o item que falta e o local da ocorrência.")
            elif len(item_solicitado.strip()) < 3:
                st.error(
                    "⚠️ Por favor, digite o nome completo do produto ou serviço.")
            elif contem_ofensa:
                st.error(
                    "🚫 Conteúdo bloqueado: utilize apenas termos adequados e reais para sinalizar carências no bairro.")
            else:
                try:
                    hash_disp = obter_pegada_digital()

                    checagem_spam = supabase.table("relatos_escassez").select("id").eq(
                        "pegada_digital", hash_disp).eq("status", "Pendente").execute()
                    if checagem_spam.data and len(checagem_spam.data) >= 3:
                        st.warning(
                            "⏳ Você já possui 3 solicitações ativas aguardando atendimento. Aguarde a baixa dos lojistas para enviar novas.")
                        st.stop()

                    texto_regiao = regiao_final.strip()
                    local_fmt = local_ocorrencia.strip().title()

                    l_data = supabase.table("locais_destino").insert(
                        {"nome_exibicao": local_fmt, "regiao_cidade": texto_regiao, "regiao_estado": "SP"}).execute()
                    l_id = l_data.data[0]["id"] if (
                        l_data and l_data.data and len(l_data.data) > 0) else None

                    if l_id:
                        sub_seg_map = "Supermercado" if aba == "produto" else (
                            "Serviços" if aba == "servico" else "Infraestrutura")

                        payload_relato = {
                            "item_solicitado": item_solicitado.strip().title(),
                            "tipo_carencia": t_e,
                            "sub_segmento": sub_seg_map,
                            "observacao_detalhe": observacao_usuario.strip() if observacao_usuario else "Sem detalhes.",
                            "contato_aviso": contato_usuario.strip(),
                            "id_local_destino": l_id,
                            "status": "Pendente",
                            "pegada_digital": hash_disp
                        }

                        supabase.table("relatos_escassez").insert(
                            payload_relato).execute()
                        st.success(
                            "🎉 Alerta registrado com sucesso! O radar do quarteirão foi atualizado.")
                        time.sleep(1.0)
                        st.session_state.aba_consumidor = "menu_triagem"
                        st.rerun()
                except Exception as ex_db:
                    st.error(
                        f"❌ Falha técnica ao salvar no banco de dados: {str(ex_db)}")
