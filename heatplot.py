
from flask import Flask, send_file, make_response 
from stock import heatmap , changegraph , companywise,rangeplot
from flask import request


app = Flask(__name__)

@app.route('/heatmap', methods=['GET'])
def heatmapplot():
    bytes_obj = heatmap()
    
    return send_file(bytes_obj,
                     attachment_filename='plot.png',
                     mimetype='image/png')

@app.route('/changegraph', methods=['GET'])
def changeplot():
    username = request.args.get('grdata')
    bytes_obj = changegraph(username)
    
    return send_file(bytes_obj,
                     attachment_filename='plot.png',
                     mimetype='image/png')

@app.route('/companywise', methods=['GET'])
def companyplot():
    i = request.args.get('grdata')
    sec = request.args.get('grdata1')
    bytes_obj = companywise(i,sec)
    
    return send_file(bytes_obj,
                     attachment_filename='plot.png',
                     mimetype='image/png')

@app.route('/range', methods=['GET'])
def rangeplot1():
    username = request.args.get('grdata')
    bytes_obj = rangeplot(username)
    
    return send_file(bytes_obj,
                     attachment_filename='plot.png',
                     mimetype='image/png')

if __name__ == '__main__':
    app.run(debug=False)

Displaying heatplot.py.
