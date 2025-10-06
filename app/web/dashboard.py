# app.py
import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import uuid
from logging import getLogger

logger = getLogger(__name__)

# Load assets (including dash_sse.js) normally
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP]
)
server = app.server

# Main layout of the chat application
app.layout = dbc.Container([
    html.H1("Conversational Chatbot", className="my-4"),
    dcc.Store(id='conversation-store', data={'history': []}),
    html.Div(id='chat-history', style={
        'height': '500px',
        'overflowY': 'auto',
        'border': '1px solid #ccc',
        'padding': '10px',
        'marginBottom': '10px'
    }),
    dbc.InputGroup([
        dbc.Input(id='user-input', placeholder="Ask a question...", autoComplete="off"),
        dbc.Button("Send", id='send-button', n_clicks=0)
    ]),
], fluid=True)


# Python callback: append user message and a bot placeholder with unique msg id
@app.callback(
    Output('conversation-store', 'data'),
    Input('send-button', 'n_clicks'),
    State('user-input', 'value'),
    State('conversation-store', 'data'),
    prevent_initial_call=True
)
def on_send(n_clicks, user_input, history_data):
    if not user_input:
        return history_data
    msg_id = str(uuid.uuid4())
    history = history_data.get('history', []) if history_data else []
    history = history + [
        { 'sender': 'user', 'message': user_input, 'id': msg_id },
        { 'sender': 'bot',  'message': '',        'id': msg_id },
    ]
    return { 'history': history }


# Render chat history; bot messages include data-msg-id for streaming
@app.callback(
    Output('chat-history', 'children'),
    Input('conversation-store', 'data')
)
def update_chat_display(conversation_data):
    chat_bubbles = []
    for item in conversation_data.get('history', []):
        sender = item.get('sender', 'unknown')
        message = item.get('message', '')
        item_id = item.get('id', '')

        # Create card body, attach data-msg-id for bot entries
        if sender == 'bot':
            body_children = html.Span(message if message else '...', **({'data-msg-id': item_id} if item_id else {}))
        else:
            body_children = message

        bubble_class = 'd-flex flex-row-reverse' if sender == 'user' else 'd-flex flex-row'
        card_color = 'primary' if sender == 'user' else 'light'
        chat_bubbles.append(html.Div([
            dbc.Card(
                dbc.CardBody(body_children),
                color=card_color,
                inverse=(card_color != 'light'),
                className='mb-2',
                style={'maxWidth': '80%'}
            )
        ], className=bubble_class))
    return chat_bubbles


# Clear input after send
@app.callback(
    Output('user-input', 'value'),
    Input('send-button', 'n_clicks'),
    prevent_initial_call=True
)
def clear_input(_):
    return ''


if __name__ == '__main__':
    app.run(debug=True, port=8051)
