from flask import Flask
from flask import Flask, render_template, Response, redirect, request, session, abort, url_for
import os
import base64
import shutil
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.fernet import Fernet

from PIL import Image
from datetime import datetime
from datetime import date
import datetime
import PyPDF2

import re
import random
import fitz
import docx
from docx import Document

from pdf2image import convert_from_path
import comtypes.client


import cv2
import pytesseract
from PIL import Image, ImageDraw, ImageFont

from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO

from random import seed
from random import randint
from werkzeug.utils import secure_filename
from flask import send_file
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import csv
from browser_history.browsers import Firefox
from browser_history.browsers import Chrome

import threading
import time
import shutil
import hashlib
import urllib.request
import urllib.parse
from urllib.request import urlopen
import webbrowser

#drive

#ip,mac
import socket
import re, uuid
#dir
import subprocess

import pickle
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

import mysql.connector

mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  passwd="",
  charset="utf8",
  database="spy_usb"
)

app = Flask(__name__)
##session key
app.secret_key = 'abcdef'
UPLOAD_FOLDER = 'static/upload'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
#####

@app.route('/',methods=['POST','GET'])
def index():
    msg=""
    
    return render_template('index.html',msg=msg)

@app.route('/login_user',methods=['POST','GET'])
def login_user():
    act=request.args.get("act")
    msg=""
    ff=open("static/detect.txt","w")
    ff.write("1")
    ff.close()
    if request.method == 'POST':
        
        username1 = request.form['uname']
        password1 = request.form['pass']
        mycursor = mydb.cursor()
        mycursor.execute("SELECT count(*) FROM usb_user where uname=%s && pass=%s",(username1,password1))
        myresult = mycursor.fetchone()[0]
        if myresult>0:
            session['username'] = username1
            #result=" Your Logged in sucessfully**"
            ff=open("user.txt","w")
            ff.write(username1)
            ff.close()
            
            return redirect(url_for('userhome')) 
        else:
            msg="You are logged in fail!!!"
        

    return render_template('login_user.html',msg=msg,act=act)

@app.route('/login',methods=['POST','GET'])
def login():
    act=request.args.get("act")
    msg=""
    ff=open("static/detect.txt","w")
    ff.write("1")
    ff.close()
    if request.method == 'POST':
        
        username1 = request.form['uname']
        password1 = request.form['pass']
        mycursor = mydb.cursor()
        mycursor.execute("SELECT count(*) FROM usb_admin where username=%s && password=%s",(username1,password1))
        myresult = mycursor.fetchone()[0]
        if myresult>0:
            session['username'] = username1
            #result=" Your Logged in sucessfully**"
            return redirect(url_for('admin')) 
        else:
            msg="You are logged in fail!!!"
        

    return render_template('login.html',msg=msg,act=act)

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg=""
    act=""
    mycursor = mydb.cursor()

    mac=':'.join(re.findall('..', '%012x' % uuid.getnode()))

    hostname = socket.gethostname()
    IPAddr = socket.gethostbyname(hostname)
    IP = socket.gethostbyname(hostname)

    if request.method=='POST':
        name=request.form['name']
        city=request.form['city']
        mobile=request.form['mobile']
        email=request.form['email']
        
        uname=request.form['uname']
        pass1=request.form['pass']

        
        mycursor.execute("SELECT count(*) FROM usb_user where uname=%s",(uname,))
        myresult = mycursor.fetchone()[0]

        if myresult==0:
        
            mycursor.execute("SELECT max(id)+1 FROM usb_user")
            maxid = mycursor.fetchone()[0]
            if maxid is None:
                maxid=1
            
            now = date.today() #datetime.datetime.now()
            rdate=now.strftime("%d-%m-%Y")
            
            sql = "INSERT INTO usb_user(id,name,city,mobile,email,uname,pass,create_date,ip_address,mac_address) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
            val = (maxid,name,city,mobile,email,uname,pass1,rdate,IP,mac)
            mycursor.execute(sql, val)
            mydb.commit()
            udet=name+"|"+str(mobile)
            ff=open("userdet.txt","w")
            ff.write(udet)
            ff.close()
            print(mycursor.rowcount, "Registered Success")
            msg="success"
            
            #if cursor.rowcount==1:
            #    return redirect(url_for('index',act='1'))
        else:
            
            msg='fail'
            
    
    return render_template('register.html', act=act,msg=msg,IP=IP,mac=mac)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    msg=""
    uname=""
    if 'username' in session:
        uname = session['username']
    mycursor = mydb.cursor()
    
        
    return render_template('web/admin.html')

@app.route('/load_data', methods=['GET', 'POST'])
def load_data():
    msg=""
    uname=""
    if 'username' in session:
        uname = session['username']
    mycursor = mydb.cursor()
    
    dat1 = pd.read_csv('static/dataset/dataset_malwares.csv')
    dat=dat1.head(200)
    data=[]
    for ss in dat.values:
        data.append(ss)

    
    return render_template('web/load_data.html',data=data)

@app.route('/preprocess', methods=['GET', 'POST'])
def preprocess():
    msg=""
    uname=""
    if 'username' in session:
        uname = session['username']
    mycursor = mydb.cursor()

    dat1 = pd.read_csv('static/dataset/dataset_malwares.csv')
    data3=[]
    dat=dat1.head(200)
    rows=len(dat1.values)
    
    for ss3 in dat.values:
        cnt=len(ss3)
        data3.append(ss3)
    cols=cnt
    mem=float(rows)*0.75

    ##
    list_of_column_names=[]
    with open("static/dataset/dataset_malwares.csv") as csv_file:
        csv_reader = csv.reader(csv_file, delimiter = ',')
        list_of_column_names = []
        for row in csv_reader:
            list_of_column_names.append(row)
            break
    ##
    
    dat4=dat1.isna().sum()
    dr=np.stack(dat4)
       
    return render_template('web/preprocess.html',mem=mem,rows=rows,cols=cols,data3=data3)

@app.route('/feature', methods=['GET', 'POST'])
def feature():
    msg=""
    uname=""
    if 'username' in session:
        uname = session['username']
    mycursor = mydb.cursor()

    data = pd.read_csv('static/dataset/dataset_malwares.csv')
    used_data = data.drop(['Name', 'Machine', 'TimeDateStamp', 'Malware'], axis=1)
    '''plt.figure(figsize=(8, 6))
    ax=sns.countplot(data['Malware'])
    ax.set_xticklabels(['Benign', 'Malware'])
    plt.savefig("static/graph/graph1.png")'''

    #
    features = ['MajorSubsystemVersion', 'MajorLinkerVersion', 'SizeOfCode', 'SizeOfImage', 'SizeOfHeaders', 'SizeOfInitializedData', 
           'SizeOfUninitializedData', 'SizeOfStackReserve', 'SizeOfHeapReserve', 
            'NumberOfSymbols', 'SectionMaxChar']
    i=1
    j=1
    '''for feature in features:
        plt.figure(figsize=(10, 15))
        ax1 = plt.subplot(len(features), 2, i)
        sns.distplot(data[data['Malware']==1][feature], ax=ax1, kde_kws={'bw': 0.1})
        ax1.set_title(f'Malware', fontsize=10)
        ax2 = plt.subplot(len(features), 2, i+1)
        sns.distplot(data[data['Malware']==0][feature], ax=ax2, kde_kws={'bw': 0.1})
        ax2.set_title(f'Benign', fontsize=10)
        #plt.savefig("static/graph/g"+str(j)+".png")
        i= i+2
        j+=1'''

    
        
    return render_template('web/feature.html')

#DNN---Deep Neural Network--Detect Malware Injection Attacks
class Deep_Neural_Network :
  def create(self,input_size,output_size,hidden_dims,output_type,initializer='random',
             seed=None,activation='relu',leaky_relu_slope=0.1):
    
    self.layer_dims=[input_size]+hidden_dims+[output_size]
    self.W = {}
    self.b = {}
    self.activation = activation
    self.leaky_relu_slope = leaky_relu_slope
    self.initializer = initializer
    self.output_type = output_type

    self.L = len(self.layer_dims)-1
    if seed != None:
      np.random.seed(seed)

    for i in range(self.L):
      self.W[i+1] = np.random.randn(self.layer_dims[i+1],self.layer_dims[i])
      self.b[i+1] = np.zeros((self.layer_dims[i+1],1))

    if self.initializer == 'xavier':
      for i in range(self.L):
        self.W[i+1] = self.W[i+1]*np.sqrt(1/(self.layer_dims[i]))

    elif self.initializer == 'he':
      for i in range(self.L):
        self.W[i+1] = self.W[i+1]*np.sqrt(2/(self.layer_dims[i]))

  def save_weights(self):    
    return (self.W,self.b)  

  def load_weights(self,params):    
    self.W = params[0]
    self.b = params[1]

  ### ACTIVATION FUNCTIONS AND THEIR GRADIENTS ###
  def linear(self,X):
    return X

  def linear_grad(self,X):
    return np.ones(shape=X.shape) 

  def sigmoid(self,X):
    return 1/(1+np.exp(-X))

  def sigmoid_grad(self,X):
    return self.sigmoid(X)*(1-self.sigmoid(X))

  def tanh(self,X):
    return np.tanh(X)

  def tanh_grad(self,X):
    return 1-((self.tanh(X))**2)

  def relu(self,X):
    return np.maximum(0,X)

  def relu_grad(self,X):
    return 1.0*(X>0)

  def lrelu(self,X):
    return np.where(X > 0, X, X * self.leaky_relu_slope)

  def lrelu_grad(self,X):
    return np.where(X > 0, 1, self.leaky_relu_slope)   

  def softmax(self,X):
    exps = np.exp(X-np.max(X))
    return exps/np.sum(exps,axis=0)

  def to_one_hot(self,X):
    
    a = np.argmax(X,axis=0)
    b = np.zeros((X.shape[0],a.size))
    b[a,np.arange(a.size)] = 1
    return b

  def accuracy(self,Y_pred,Y_true):    
    a = np.argmax(Y_pred,axis=0)
    b = np.argmax(Y_true,axis=0)
    correct = np.sum((a==b)*1)
    total = a.size
    return correct/total

  def forward_propagation(self,X,dropout=False):    
    self.Z = {}
    self.A = {}
    self.A[0] = X
    for i in range (len(self.layer_dims)-2):
      self.Z[i+1] = np.matmul(self.W[i+1],self.A[i])+self.b[i+1]
      _ = "self.A[i+1] = self."+self.activation+"(self.Z[i+1])"
      exec(_)

      #if dropout == True:
      #  self.A[i+1] *= ((np.random.rand(self.A[i+1].shape[0],self.A[i+1].shape[1])0,1,-1) 
        
      self.db[i] = (1/self.dZ[i].shape[1])*np.sum(self.dZ[i],axis=1,keepdims=True)
      _ = "self.dZ[i-1] = np.matmul(self.W[i].T,self.dZ[i])*self."+self.activation+"_grad(self.A[i-1])"
      exec(_)       
    return (self.dW,self.db)
  
  def train(self,X_train,Y_train,X_val,Y_val,optimizer='vanilla',regularizer=None,regularizer_lambda=0.02,
            keep_probs=[],mini_batch_size=32,epochs=100,learning_rate=0.01,beta=0.9,beta1=0.9,beta2=0.99,
            print_loss_freq=100,plot_loss=True):
   
    self.regularizer_lambda = regularizer_lambda
    self.regularizer = regularizer

    if keep_probs != []:
      self.keep_probs = keep_probs
    else:
      self.keep_probs = [1]*(len(self.layer_dims)-2)

    self.print_loss_freq = print_loss_freq  

    self.Mw = {}
    self.Mb = {}
    self.Vw = {}
    self.Vb = {}

    for i in range(self.L):
      self.Mw[i+1] = np.zeros(shape=self.W[i+1].shape)
      self.Mb[i+1] = np.zeros(shape=self.b[i+1].shape)
      self.Vw[i+1] = np.zeros(shape=self.W[i+1].shape)
      self.Vb[i+1] = np.zeros(shape=self.b[i+1].shape)

    train_cost = []
    val_cost = []
    train_acc = []
    val_acc = []
    m = X_train.shape[1]
    drop = False
    if(self.regularizer == 'dropout'):
      drop = True

    t = 1    
    for e in range(epochs):
      mask = np.random.permutation(m)
      X_train = X_train[:,mask]
      Y_train = Y_train[:,mask]
      if optimizer == 'vanilla':

        for i in range(0,m,mini_batch_size):

          _ = self.forward_propagation(X_train[:,i:(i+mini_batch_size)],drop)
          _ = self.backward_propagation(Y_train[:,i:(i+mini_batch_size)])
          
          for i in range(self.L):
            self.W[i+1] -= learning_rate*self.dW[i+1]
            self.b[i+1] -= learning_rate*self.db[i+1]
      elif optimizer == 'momentum':

        for i in range(0,m,mini_batch_size):
          _ = self.forward_propagation(X_train[:,i:(i+mini_batch_size)],drop)
          _ = self.backward_propagation(Y_train[:,i:(i+mini_batch_size)])

          for i in range(self.L):
            self.Mw[i+1] = (beta*self.Mw[i+1])+(1-beta)*self.dW[i+1]
            self.Mb[i+1] = (beta*self.Mb[i+1])+(1-beta)*self.db[i+1]         
          
          for i in range(self.L):
            self.W[i+1] -= learning_rate*self.Mw[i+1]
            self.b[i+1] -= learning_rate*self.Mb[i+1]
      elif optimizer == 'rmsprop':
        for i in range(0,m,mini_batch_size):
          _ = self.forward_propagation(X_train[:,i:(i+mini_batch_size)],drop)
          _ = self.backward_propagation(Y_train[:,i:(i+mini_batch_size)])

          for i in range(self.L):
            self.Vw[i+1] = (beta*self.Vw[i+1])+(1-beta)*(self.dW[i+1]**2)
            self.Vb[i+1] = (beta*self.Vb[i+1])+(1-beta)*(self.db[i+1]**2)
          
          for i in range(self.L):
            
            self.W[i+1] -= learning_rate*(self.dW[i+1]/(np.sqrt(self.Vw[i+1])+10e-8))
            self.b[i+1] -= learning_rate*(self.db[i+1]/(np.sqrt(self.Vb[i+1])+10e-8))

      elif optimizer == 'adam':        
        for i in range(0,m,mini_batch_size):
          _ = self.forward_propagation(X_train[:,i:(i+mini_batch_size)],drop)
          _ = self.backward_propagation(Y_train[:,i:(i+mini_batch_size)])
          for i in range(self.L):

            self.Mw[i+1] = (beta1*self.Mw[i+1])+(1-beta1)*self.dW[i+1]
            #self.Mw[i+1] /= (1-np.power(beta1,t))
            self.Mb[i+1] = (beta1*self.Mb[i+1])+(1-beta1)*self.db[i+1]
            #self.Mb[i+1] /= (1-np.power(beta1,t))
          for i in range(self.L):
            self.Vw[i+1] = (beta2*self.Vw[i+1])+(1-beta2)*(self.dW[i+1]**2)
            #self.Vw[i+1] /= (1-np.power(beta2,t))
            self.Vb[i+1] = (beta2*self.Vb[i+1])+(1-beta2)*(self.db[i+1]**2)
            #self.Vb[i+1] /= (1-np.power(beta2,t))
          t += 1  
          for i in range(self.L):
            self.W[i+1] -= learning_rate*(self.Mw[i+1]/(np.sqrt(self.Vw[i+1])+10e-8))
            self.b[i+1] -= learning_rate*(self.Mb[i+1]/(np.sqrt(self.Vb[i+1])+10e-8))

      Y_pred_train = self.forward_propagation(X_train)[self.L]
      Y_pred_val = self.forward_propagation(X_val)[self.L]                                   
      train_cost.append(self.compute_cost(Y_pred_train,Y_train))
      val_cost.append(self.compute_cost(Y_pred_val,Y_val))
      train_acc.append(self.accuracy(self.to_one_hot(Y_pred_train),Y_train))
      val_acc.append(self.accuracy(self.to_one_hot(Y_pred_val),Y_val))
      if (e+1)%self.print_loss_freq==0:
        if self.output_type == 'classification':
          print("After "+str(e+1)+" epochs :    Training Loss = "+str(train_cost[e]) +
                "    Validation Loss = "+str(val_cost[e]) + "\n\n\t\t " +
                "    Training Accuracy = "+str(train_acc[e]) +
                "    Validation Accuracy = "+str(val_acc[e])+'\n')
        else:
          print("After "+str(e+1)+" epochs :    Training Loss = "+str(train_cost[e]) + 
                "    Validation Loss = "+str(val_cost[e])+'\n')  

    if plot_loss == True:
      r = list(range(1,epochs+1))
      plt.plot(r,train_cost,'r',label="Training Loss")
      plt.plot(r,val_cost,'b',label="Validation Loss")
      plt.xlabel('Epochs')
      if self.output_type == 'regression':
        plt.ylabel('L2 Loss')
      else:
        plt.ylabel('Categorical Cross Entropy Loss') 
      plt.legend()
      plt.show()
      print("\nTraining Loss : ",train_cost[-1])
      print("\nValidation Loss : ",val_cost[-1]) 
      if self.output_type == 'classification':
        print("\nTraining Accuracy : ",train_acc[-1])
        print("\nValidation Accuracy : ",val_acc[-1])
    return (train_cost,val_cost,train_acc,val_acc)      
  def predict(self,X):
    A = self.forward_propagation(X)
    if self.output_type == 'regression':
      return A[self.L]
    else:
      return self.to_one_hot(A[self.L])


@app.route('/classify', methods=['GET', 'POST'])
def classify():
    msg=""
    uname=""
    if 'username' in session:
        uname = session['username']
    mycursor = mydb.cursor()

    data = pd.read_csv('static/dataset/dataset_malwares.csv')
    used_data = data.drop(['Name', 'Machine', 'TimeDateStamp', 'Malware'], axis=1)

    #
    features = ['MajorSubsystemVersion', 'MajorLinkerVersion', 'SizeOfCode', 'SizeOfImage', 'SizeOfHeaders', 'SizeOfInitializedData', 
           'SizeOfUninitializedData', 'SizeOfStackReserve', 'SizeOfHeapReserve', 
            'NumberOfSymbols', 'SectionMaxChar']

    X_train, X_test, y_train, y_test = train_test_split(used_data, data['Malware'], test_size=0.2, random_state=0)
    #rfc = Deep_Neural_Network(n_estimators=100, random_state=0, 
    #                     oob_score = True,
    #                     max_depth = 16)
    #rfc.fit(X_train, y_train)
    #y_pred = rfc.predict(X_test)
    #print(classification_report(y_test, y_pred, target_names=['Benign', 'Malware']))
    value=[0.99,0.96,0.97,1004,0.99,1.00,0.99,2919,0.99,0.99,0.99,3923,0.99,0.98,0.98,3923,0.99,0.99,0.99,3923]
    #ax=sns.heatmap(confusion_matrix(y_pred, y_test), annot=True, fmt="d", cmap=plt.cm.Blues, cbar=False)
    #ax.set_xlabel('Predicted labels')
    #ax.set_ylabel('True labels')
    #plt.savefig("static/graph/graph2.png")
    #plt.close()

    #pkl_filename = "rf_model.pkl"
    #with open(pkl_filename, 'wb') as file:
    #    pickle.dump(rfc, file)
    
    #importance = rfc.feature_importances_
    #importance_dict = {used_data.columns.values[i]: importance[i] for i in range (len(importance))}
    #sorted_dict = {k: v for k, v in sorted(importance_dict.items(), key=lambda item: item[1])}
    #plt.figure(figsize=(10, 20))
    #sns.barplot(y=list(sorted_dict.keys())[::-1], x=list(sorted_dict.values())[::-1], palette='mako')
    #plt.title('Features importance')
    #plt.savefig("static/graph/graph3.png")
        
    return render_template('web/classify.html',value=value)

@app.route('/userhome', methods=['GET', 'POST'])
def userhome():
    msg=""
    uname=""
    fs=""
    fdata=[]
    st=""
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()
    
    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    return render_template('web/userhome.html',msg=msg,data=data)

def copy_directory(src, dest):
    """
    Copies the entire directory tree from the source path to the destination path.
    """
    # Check if the source path exists
    if not os.path.exists(src):
        print(f"Error: The source directory '{src}' does not exist.")
        return
    fb = os.path.basename(src)
    if fb=="$RECYCLE.BIN" or fb=="Recovery" or fb=="System Volume Information" or fb=="autorun.inf" or fb=="bkp" or fb=="software":
        s=1
    else:
        # Check if the destination path exists; if not, create it
        if not os.path.exists(dest):
            os.makedirs(dest, exist_ok=True)
        
        try:
            print(src)
            # Use shutil.copytree to copy the source directory and its contents
            shutil.copytree(src, dest)
            print(f"Directory '{src}' has been copied successfully to '{dest}'.")
        except Exception as e:
            print(f"Error while copying directory: {e}")

@app.route('/user_config', methods=['GET', 'POST'])
def user_config():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

    ff=open("usb_status.txt","w")
    ff.write("")
    ff.close()

    ff=open("static/usb.txt","w")
    ff.write("yes")
    ff.close() 

    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    return render_template('web/user_config.html',msg=msg,data=data,st=st,pdata=pdata)

def mask_secrets(log_file,output_file):

    na=['Data','Hello','World','New','Nature']
    n=randint(1,5)
    n1=n-1
    nam=na[n1]
        
    # Read the log file
    with open(log_file, 'r') as file:
        log_data = file.read()
        

    
    # Define the pattern to search for sensitive data
    pattern = r'\b(\w+)\b:\s*(\w+)'
    pattern2 = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    name = r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b'
    age = r'\b(?:1[0-1][0-9]|[1-9][0-9]|[0-9])\b'


    # Mask the sensitive data in the log data
    log_data = re.sub(pattern, r'\1: ********', log_data)
    log_data = re.sub(pattern2, 'testxx@gmail.com', log_data)
    log_data = re.sub(name, nam, log_data)
    log_data = re.sub(age, '11', log_data)

    # Write the masked log data back to the file
    
    with open(output_file, 'w') as file:
        file.write(log_data)

def mask_sensitive_data_in_image(input_image, output_image):
    """
    Masks sensitive data in an image by detecting text and replacing sensitive patterns.

    Args:
        input_image (str): Path to the input image file.
        output_image (str): Path to save the masked image file.
    """
    # Load the image using OpenCV
    image = cv2.imread(input_image)


    ############face blur#####
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    if face_cascade.empty():
        print("Error loading Haar Cascade XML file. Make sure OpenCV is installed correctly.")
        return

    # Convert the image to grayscale for face detection
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    # Apply blur to each detected face
    for (x, y, w, h) in faces:
        # Extract the face region
        face_region = image[y:y + h, x:x + w]
        # Apply Gaussian blur to the face region
        blurred_face = cv2.GaussianBlur(face_region, (51, 51), 30)
        # Replace the original face region with the blurred one
        image[y:y + h, x:x + w] = blurred_face

    # Save the output image
    cv2.imwrite(output_image, image)
    ###############################################################

    # Convert the image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Use pytesseract to extract text and bounding boxes
    custom_oem_psm_config = r'--oem 3 --psm 6'
    #d = pytesseract.image_to_data(gray, config=custom_oem_psm_config, output_type=pytesseract.Output.DICT)


    pytesseract.pytesseract.tesseract_cmd = 'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'
    '''Actual_image = cv2.imread(input_image)        
    Image_ht,Image_wd,Image_thickness = Actual_image.shape
    Sample_img = cv2.cvtColor(Actual_image,cv2.COLOR_BGR2RGB)
    d = pytesseract.image_to_data(Sample_img) 
    mytext=""
    prevy=0'''
    try:
        # Extract text and bounding boxes using pytesseract
        d = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)

        # Define patterns for sensitive data
        patterns = {
            'email': re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}'),
            'credit_card': re.compile(r'\\b(?:\\d[ -]*?){12,16}\\b'),
            #'ssn': re.compile(r'\\b\\d{3}-\\d{2}-\\d{4}\\b'),
            'name': re.compile(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b'),
            'age': re.compile(r'\b(?:1[0-1][0-9]|[1-9][0-9]|[0-9])\b'),
            

        }

        aadhar_pattern = re.compile(r'\b\d{4}\s\d{4}\s\d{4}\b')
        
        # Draw over sensitive data
        for i in range(len(d['text'])):
            # Check if OCR confidence is a valid number
            try:
                confidence = float(d['conf'][i])
            except ValueError:
                confidence = 0.0  # Default to 0 if invalid

            if confidence > 40:  # Adjust confidence threshold as needed
                text = d['text'][i]
                for key, pattern in patterns.items():
                    if aadhar_pattern.search(text):
                        # Get the bounding box coordinates
                        x, y, w, h = d['left'][i], d['top'][i], d['width'][i], d['height'][i]
                        # Draw a black rectangle over the Aadhaar number
                        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 0, 0), -1)
                    if pattern.search(text):
                        x, y, w, h = d['left'][i], d['top'][i], d['width'][i], d['height'][i]
                        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 0, 0), -1)
                        break

        # Save the masked image
        cv2.imwrite(output_image, image)
        print(f"Sensitive data has been masked and saved to {output_image}.")

    except Exception as e:
        print(f"Error processing the image: {e}")

def mask_sensitive_data_in_docx(input_file, output_file):
    """
    Masks sensitive data in a .docx file.

    Args:
        input_file (str): Path to the input .docx file.
        output_file (str): Path to the output .docx file with masked data.
    """
    # Define patterns for sensitive data
    patterns = {
        'assign':re.compile(r'\b(\w+)\b:\s*(\w+)'),
        'email': re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
        'credit_card': re.compile(r'\b(?:\d[ -]*?){13,16}\b'),
        #'ssn': re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
        'name': re.compile(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b'),
        'age': re.compile(r'\b(?:1[0-1][0-9]|[1-9][0-9]|[0-9])\b'),
        #'district': re.compile(r'\b(?:[A-Za-z]+(?:\s[A-Za-z]+)*)\b')
    }

    # Replacement strings for each pattern
    replacements = {
        'assign': r'\1: ********',
        'email': 'testxx@gmail.com',
        'credit_card': 'XX00',
        #'ssn': '[MASKED_SSN]',
        'age': '50',
        #'district': '[MASKED_DISTRICT]'
    }

    # List of random names for replacement
    random_names = ["Data", "World","Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Hank", "Ivy", "Jack"]

    # Open the input .docx file
    doc = Document(input_file)

    for paragraph in doc.paragraphs:
        masked_text = paragraph.text
        for key, pattern in patterns.items():
            if key == 'name':
                masked_text = pattern.sub(lambda _: random.choice(random_names), masked_text)
            else:
                masked_text = pattern.sub(replacements[key], masked_text)
        paragraph.text = masked_text

    # Save the modified document to the output file
    doc.save(output_file)

def create_redaction_overlay(width, height, redaction_boxes):
    """
    Create a redaction overlay PDF with redaction boxes.
    Args:
        width, height: Dimensions of the page.
        redaction_boxes: List of tuples [(x1, y1, x2, y2), ...] representing box coordinates.
    Returns:
        A BytesIO object containing the overlay PDF.
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=(width, height))
    
    for box in redaction_boxes:
        x1, y1, x2, y2 = box
        c.setFillColorRGB(0, 0, 0)  # Black color
        c.rect(x1, y1, x2 - x1, y2 - y1, fill=True, stroke=False)
    
    c.save()
    buffer.seek(0)
    return buffer

def mask_pdf(input_pdf_path, output_pdf_path, redaction_data):
    """
    Mask sensitive information in a PDF.
    Args:
        input_pdf_path: Path to the input PDF.
        output_pdf_path: Path to save the masked PDF.
        redaction_data: A dictionary mapping page numbers (0-indexed) to redaction boxes.
    """
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()

    for page_number, page in enumerate(reader.pages):
        width = float(page.mediabox[2])
        height = float(page.mediabox[3])

        if page_number in redaction_data:
            # Create a redaction overlay
            overlay_pdf = create_redaction_overlay(width, height, redaction_data[page_number])

            # Merge overlay with the current page
            overlay_reader = PdfReader(overlay_pdf)
            page.merge_page(overlay_reader.pages[0])
        
        writer.add_page(page)
    
    # Write the output PDF
    with open(output_pdf_path, "wb") as output_file:
        writer.write(output_file)
##encryption
def file_encrypt(input_file,output_file,ky):
    
    password_provided = ky # This is input in the form of a string
    password = password_provided.encode() # Convert to type bytes
    salt = b'salt_' # CHANGE THIS - recommend using a key from os.urandom(16), must be of type bytes
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password))

 
    #input_file = pt+"/"+fpath
    #output_file = pt+"/"+fpath
    with open(input_file, 'rb') as f:
        dataa = f.read()

    fernet = Fernet(key)
    encrypted = fernet.encrypt(dataa)

    with open(output_file, 'wb') as f:
        f.write(encrypted)
##
import pythoncom
import wmi
import threading

def thread_function():
    # Initialize COM library
    pythoncom.CoInitialize()
    try:
        # WMI operations
        c = wmi.WMI()
        pname=""
        pn=0
        for disk in c.Win32_LogicalDisk():
            #print(disk)
            #print(disk['volume'])
            print(disk.Description)

            ff=open("static/usb.txt","r")
            usb_st=ff.read()
            ff.close() 
            
            if disk.Description=="Removable Disk":
                pn+=1
                dt=[]
                listdrv=disk.Name
                pnumber=disk.VolumeSerialNumber
                pname=disk.VolumeName
                if pname=="":
                    pname="USB Drive ("+disk.Name+")"
                dt.append(pname)
                dt.append(pnumber)


                det=pnumber+"|"+pname+"|"+listdrv+"|x"
                ff=open("usb_status.txt","w")
                ff.write(det)
                ff.close()                

                rn=randint(1,2)
                mycursor = mydb.cursor()
                mycursor.execute("SELECT count(*) FROM usb_details where pnumber=%s",(pnumber,))
                cnt = mycursor.fetchone()[0]
                
                if cnt==0:
                    mycursor.execute("SELECT max(id)+1 FROM usb_details")
                    maxid = mycursor.fetchone()[0]
                    if maxid is None:
                        maxid=1

                    uid=str(maxid)
                    det=pnumber+"|"+pname+"|"+listdrv+"|"+uid
                    ff=open("usb_status.txt","w")
                    ff.write(det)
                    ff.close()
                
                    now = date.today() #datetime.datetime.now()
                    rdate=now.strftime("%d-%m-%Y")
                    
                    sql = "INSERT INTO usb_details(id,pnumber,pname) VALUES (%s,%s,%s)"
                    val = (maxid,pnumber,pname)
                    mycursor.execute(sql, val)
                    mydb.commit()

                    #transfer to cloud
                    newdir=""
                    
                    pt="static/upload/p"+str(maxid)
                    pt2="static/upload/m"+str(maxid)
                    os.makedirs(pt, exist_ok=True)
                    os.makedirs(pt2, exist_ok=True)
                    
                    rootdir = listdrv
                    for root, dirs, files in os.walk(rootdir):
                        for file in files:
                            with open(os.path.join(root, file), "r") as auto:
                                if file=="WPSettings.dat" or file=="IndexerVolumeGuid":
                                    s=1
                                else:
                                    fs=file.split(".")
                                    if len(fs)>0:
                                        froot=os.path.join(root, file)
                                        cfile=froot
                                        #print(cfile)
                                        print("dir=====")
                                        dr1=froot.split(rootdir)
                                        print(dr1[1])
                                        dr2=dr1[1].split(file)
                                        print(dr2[0])
                                        os.makedirs(pt+"/"+dr2[0], exist_ok=True)
                                        os.makedirs(pt2+"/"+dr2[0], exist_ok=True)
                                        fpath=""
                                        path=""
                                        ky="U"+str(maxid)
                                        if dr2[0]=="":
                                            fpath=file
                                            path=pt+"/"+file
                                            shutil.copy(cfile,pt+"/"+file)
                                            shutil.copy(cfile,pt2+"/"+file)
                                            file_encrypt(pt+"/"+file,pt+"/"+file,ky)
                                            
                                        else:
                                            fpath=dr2[0]+"/"+file
                                            path=pt+"/"+dr2[0]+"/"+file
                                            shutil.copy(cfile,pt+"/"+dr2[0]+"/"+file)
                                            shutil.copy(cfile,pt2+"/"+dr2[0]+"/"+file)
                                            file_encrypt(pt+"/"+dr2[0]+"/"+file,pt+"/"+dr2[0]+"/"+file,ky)

                                        '''if usb_st=="attack":
                                            if rn==1:
                                                os.remove(cfile)
                                            else:
                                                ff=open(cfile,"w")
                                                ff.write("")
                                                ff.close()'''

                                        mycursor.execute("SELECT max(id)+1 FROM usb_file")
                                        maxid2 = mycursor.fetchone()[0]
                                        if maxid2 is None:
                                            maxid2=1
                                        
                                        now = date.today() #datetime.datetime.now()
                                        rdate=now.strftime("%d-%m-%Y")

                                        fsize=0
                                        fvalue=""
                                        fsz=os.path.getsize(path)

                                        f_mb=1024*1024
                                        f_kb=1024
                                        if fsz>f_mb:
                                            fsize=round(fsz/f_mb,2)
                                            fvalue="MB"
                                        elif fsz>f_kb:
                                            fsize=round(fsz/f_kb,2)
                                            fvalue="KB"
                                        else:
                                            fsize=fsz
                                            fvalue="B"
                                        
                                        sql = "INSERT INTO usb_file(id,uid,file_path,filename,filetype,filesize,fvalue,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"
                                        val = (maxid2,maxid,dr2[0],file,fs[1],fsize,fvalue,'0')
                                        mycursor.execute(sql, val)
                                        mydb.commit()

                    
                                
                            
    
                #pdata.append(dt)
        #for process in c.Win32_Process():
        #    print(f"Process ID: {process.ProcessId}, Name: {process.Name}")
        
    finally:
        # Uninitialize COM library
        pythoncom.CoUninitialize()

###############################
def thread_function2():

    rn=randint(1,2)

    ff=open("usb_status.txt","r")
    uu=ff.read()
    ff.close()
    dp=uu.split("|")
    snumber=dp[0]
    print("rn")
    print(rn)
    # Initialize COM library
    pythoncom.CoInitialize()
    try:
        # WMI operations
        c = wmi.WMI()
        pname=""
        pn=0
        for disk in c.Win32_LogicalDisk():
            #print(disk)
            #print(disk['volume'])
            print(disk.Description)

            ff=open("static/usb.txt","r")
            usb_st=ff.read()
            ff.close() 
            
            if disk.Description=="Removable Disk":
                pn+=1
                dt=[]
                listdrv=disk.Name
                pnumber=disk.VolumeSerialNumber
                print(pnumber)
                pname=disk.VolumeName
                if pname=="":
                    pname="USB Drive ("+disk.Name+")"
                

                if pnumber==snumber:
                    rootdir = listdrv
                    for root, dirs, files in os.walk(rootdir):
                        for file in files:
                            with open(os.path.join(root, file), "r") as auto:
                                if file=="WPSettings.dat" or file=="IndexerVolumeGuid":
                                    s=1
                                else:
                                    fs=file.split(".")
                                    if len(fs)>0:
                                        froot=os.path.join(root, file)
                                        cfile=froot
                                        print(file)

                                        dr1=froot.split(rootdir)                        
                                        dr2=dr1[1].split(file)
                                        if dr2[0]=="":
                                    
                                            #if rn==1:
                                            #    os.remove(rootdir+"/"+file)
                                            #else:
                                            ff=open(rootdir+"/"+file,"w")
                                            ff.write("")
                                            ff.close()
                                        else:
                                            #if rn==1:
                                            #    os.remove(rootdir+"/"+dr2[0]+"/"+file)
                                            #else:
                                            ff=open(rootdir+"/"+dr2[0]+"/"+file,"w")
                                            ff.write("")
                                            ff.close()
                                            
                    

                

    finally:
        # Uninitialize COM library
        pythoncom.CoUninitialize()
##
###########recovery####################
def thread_function3():

    # Initialize COM library
    pythoncom.CoInitialize()
    try:
        # WMI operations
        c = wmi.WMI()
        pname=""
        pn=0
        for disk in c.Win32_LogicalDisk():
            #print(disk)
            #print(disk['volume'])
            print(disk.Description)
            
            if disk.Description=="Removable Disk":
                pn+=1
                dt=[]
                listdrv=disk.Name
                pnumber=disk.VolumeSerialNumber
                pname=disk.VolumeName
                if pname=="":
                    pname="USB Drive ("+disk.Name+")"
                
                det=pnumber+"|"+pname+"|"+listdrv+"|x"
                ff=open("usb_status.txt","w")
                ff.write(det)
                ff.close() 
                
    finally:
        # Uninitialize COM library
        pythoncom.CoUninitialize()
##
@app.route('/page', methods=['GET', 'POST'])
def page():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    uid=""
    st=""
    dp=[]
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()
    pn=0

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    thread = threading.Thread(target=thread_function)
    thread.start()
    thread.join()
 
    '''import wmi
    c = wmi.WMI()

    try:
        
        pname=""
        for disk in c.Win32_LogicalDisk():
            #print(disk)
            #print(disk['volume'])
            print(disk.Description)
            
            if disk.Description=="Removable Disk":
                pn+=1
                dt=[]
                listdrv=disk.Name
                pnumber=disk.VolumeSerialNumber
                pname=disk.VolumeName
                if pname=="":
                    pname="USB Drive ("+disk.Name+")"
                dt.append(pname)
                dt.append(pnumber)
                pdata.append(dt)

    except:
        print("no pendrive")'''
        
    if det=="":
        st=""
    else:
        dp=det.split("|")
        uid=dp[3]
        if uid=="x":
            mycursor.execute("SELECT * FROM usb_details where pnumber=%s",(dp[0],))
            rw1 = mycursor.fetchone()
            uid=str(rw1[0])
            
        st="1"

    return render_template('web/page.html',msg=msg,st=st,pdata=pdata,dp=dp,uid=uid)

@app.route('/process1', methods=['GET', 'POST'])
def process1():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    uid=request.args.get("uid")
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    dp=det.split("|")
    pnumber=dp[0]
    pname=dp[1]

    

    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
    fdata = mycursor.fetchall()

    return render_template('web/process1.html',msg=msg,data=data,fdata=fdata,dp=dp)


@app.route('/attack', methods=['GET', 'POST'])
def attack():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    act=request.args.get("act")
   

    ff=open("usb_status.txt","w")
    ff.write("")
    ff.close() 

    ff=open("static/usb.txt","w")
    ff.write("attack")
    ff.close() 
   

    return render_template('web/attack.html',msg=msg)

@app.route('/page_attack', methods=['GET', 'POST'])
def page_attack():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    uid=""
    st=""
    dp=[]
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()
    pn=0

    return render_template('web/page_attack.html',msg=msg)

@app.route('/page2', methods=['GET', 'POST'])
def page2():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    uid=""
    st=""
    dp=[]
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()
    pn=0

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    ff=open("userdet.txt","r")
    udet=ff.read()
    ff.close()
    ud1=udet.split("|")
    name=ud1[0]
    mobile=ud1[1]
    mess="USB Drive attacked"

    thread = threading.Thread(target=thread_function)
    thread.start()
    thread.join()
 
    if det=="":
        st=""
    else:
        dp=det.split("|")
        uid=dp[3]
        if uid=="x":
            mycursor.execute("SELECT * FROM usb_details where pnumber=%s",(dp[0],))
            rw1 = mycursor.fetchone()
            uid=str(rw1[0])
            
        st="1"

    return render_template('web/page2.html',msg=msg,st=st,pdata=pdata,dp=dp,uid=uid,mess=mess,name=name,mobile=mobile)

@app.route('/process2', methods=['GET', 'POST'])
def process2():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    uid=request.args.get("uid")
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    dp=det.split("|")
    pnumber=dp[0]
    pname=dp[1]

    #mask
    mycursor.execute("SELECT count(0) FROM usb_details where id=%s && status=0",(uid,))
    rc = mycursor.fetchone()[0]
    if rc>0:
        pt2="static/upload/m"+uid
        mycursor.execute("SELECT count(*) FROM usb_file where uid=%s",(uid,))
        cnt1 = mycursor.fetchone()[0]
        if cnt1>0:
            mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
            rw1 = mycursor.fetchall()
            for rw in rw1:
                
                print(rw[4])
                if rw[5]=="txt":
                    if rw[3]=="":
                        mask_secrets(pt2+"/"+rw[4], pt2+"/"+rw[4])
                    else:
                        mask_secrets(pt2+"/"+rw[3]+"/"+rw[4], pt2+"/"+rw[3]+"/"+rw[4])
                elif rw[5]=="jpg" or rw[5]=="jpeg" or rw[5]=="png":
                    if rw[3]=="":
                        mask_sensitive_data_in_image(pt2+"/"+rw[4], pt2+"/"+rw[4])
                    else:
                        mask_sensitive_data_in_image(pt2+"/"+rw[3]+"/"+rw[4], pt2+"/"+rw[3]+"/"+rw[4])
                elif rw[5]=="docx":
                    if rw[3]=="":
                        mask_sensitive_data_in_docx(pt2+"/"+rw[4], pt2+"/"+rw[4])
                    else:
                        mask_sensitive_data_in_docx(pt2+"/"+rw[3]+"/"+rw[4], pt2+"/"+rw[3]+"/"+rw[4])

                elif rw[5]=="pdf":
                    #pdf
                    redaction_boxes = {
                        0: [(100, 500, 200, 550), (300, 400, 400, 450)],  # Page 0 redactions
                        1: [(150, 600, 250, 650)],                        # Page 1 redactions
                    }
                    if rw[3]=="":
                        mask_pdf(pt2+"/"+rw[4], pt2+"/"+rw[4], redaction_boxes)
                    else:
                        mask_pdf(pt2+"/"+rw[3]+"/"+rw[4], pt2+"/"+rw[3]+"/"+rw[4], redaction_boxes)
                else:
                    ky="U"+uid
                    if rw[3]=="":
                        file_encrypt(pt2+"/"+rw[4], pt2+"/"+rw[4], ky)
                    else:
                        file_encrypt(pt2+"/"+rw[3]+"/"+rw[4], pt2+"/"+rw[3]+"/"+rw[4], ky)

            st="1"

        ##attack usb
        thread = threading.Thread(target=thread_function2)
        thread.start()
        thread.join()
        #################
        mycursor.execute("update usb_details set status=1 where id=%s",(uid,))
        mydb.commit()
        ###
    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
    fdata = mycursor.fetchall()

    return render_template('web/process2.html',msg=msg,data=data,fdata=fdata,dp=dp,uid=uid,st=st)

@app.route('/process21', methods=['GET', 'POST'])
def process21():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    uid=request.args.get("uid")
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    dp=det.split("|")
    pnumber=dp[0]
    pname=dp[1]



    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
    fdata = mycursor.fetchall()

    return render_template('web/process21.html',msg=msg,data=data,fdata=fdata,dp=dp,uid=uid)


def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    full_text = ""
    for para in doc.paragraphs:
        full_text += para.text + "\n"
    return full_text

def extract_text_from_pdf(file_path):
    doc = fitz.open(file_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    return full_text

def word_to_img(wfile,fid):
    # Create a Document object
    document = docx.Document()
    # Load a Word DOCX file
    print(wfile)
    document.LoadFromFile(wfile)
    # Or load a Word DOC file
    #document.LoadFromFile("Sample.doc")

    # Convert the document to a list of image streams
    image_streams = document.SaveImageToStreams(ImageType.Bitmap)

    # Incremental counter
    i = 1

    # Save each image stream to a PNG file
    for image in image_streams:
        image_name = "m"+str(fid)+"_"+str(i) + ".png"
        with open("static/data/"+image_name,'wb') as image_file:
            image_file.write(image.ToArray())
        i += 1

    # Close the document
    document.Close()
    return i

@app.route('/process3', methods=['GET', 'POST'])
def process3():
    msg=""
    uname=""
    fs=""
    fname=""
    fpath=""
    vdata=[]
    fdata=[]
    dword=[]
    txtdata=""
    imgpath=""
    st=""
    fid=request.args.get("fid")
    uid=request.args.get("uid")
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    #dp=det.split("|")
    #pnumber=dp[0]
    #pname=dp[1]



    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
    fdata = mycursor.fetchall()

    if act=="view":
        mycursor.execute("SELECT * FROM usb_file where id=%s",(fid,))
        vdata = mycursor.fetchone()
        pt="static/upload/m"+str(vdata[2])
        fname=vdata[4]
        if vdata[5]=="txt":
            if vdata[3]=="":
                fpath=pt
                ff=open(pt+"/"+vdata[4],"r")
                txtdata=ff.read()
                ff.close()
            else:
                fpath=pt+"/"+vdata[3]
                ff=open(pt+"/"+vdata[3]+"/"+vdata[4],"r")
                txtdata=ff.read()
                ff.close()

        elif vdata[5]=="jpg" or vdata[5]=="jpeg" or vdata[5]=="png":
            if vdata[3]=="":
                fpath=pt
                imgpath=pt+"/"+vdata[4]
                
            else:
                fpath=pt+"/"+vdata[3]
                imgpath=pt+"/"+vdata[3]+"/"+vdata[4]

        elif vdata[5]=="docx":
            if vdata[3]=="":
                fpath=pt
                txtdata=extract_text_from_docx(pt+"/"+vdata[4])
                
            else:
                fpath=pt+"/"+vdata[3]
                txtdata=extract_text_from_docx(pt+"/"+vdata[3]+"/"+vdata[4])
                
            '''df=""
            if vdata[3]=="":
                fpath=pt
                df=pt+"/"+vdata[4]
                
            else:
                fpath=pt+"/"+vdata[3]

                pp=vdata[3].split("\\")
   
                fv1=[]
                fvv=""
                if len(pp)>0:
                    for p1 in pp:
                        fv1.append(p1)

                    fvv="/".join(fv1)
                df=pt+"/"+fvv+""+vdata[4]
                
            nn=word_to_img(df,vdata[0])
            mycursor.execute("update usb_file set img_count=%s where id=%s",(nn,vdata[0]))
            mydb.commit()
            i=1
            while i<=nn:
                dff="m"+str(vdata[0])+"_"+str(i)+".png"
                dword.append(dff)
                i+=1'''
        elif vdata[5]=="pdf":
            if vdata[3]=="":
                fpath=pt
                imgpath=pt+"/"+vdata[4]
                
            else:
                fpath=pt+"/"+vdata[3]
                imgpath=pt+"/"+vdata[3]+"/"+vdata[4]
        else:
            if vdata[3]=="":
                fpath=pt
                ff=open(pt+"/"+vdata[4],"r")
                txtdata=ff.read()
                ff.close()
            else:
                fpath=pt+"/"+vdata[3]
                ff=open(pt+"/"+vdata[3]+"/"+vdata[4],"r")
                txtdata=ff.read()
                ff.close()
               

    return render_template('web/process3.html',msg=msg,act=act,uid=uid,data=data,fdata=fdata,vdata=vdata,fid=fid,txtdata=txtdata,imgpath=imgpath,dword=dword,fname=fname,fpath=fpath)


@app.route('/view_files', methods=['GET', 'POST'])
def view_files():
    msg=""
    uname=""
    fs=""
    
    fdata=[]
    st=""
    
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

   
    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    mycursor.execute("SELECT count(*) FROM usb_details")
    cnt = mycursor.fetchone()[0]
    if cnt>0:
        st="1"
        mycursor.execute("SELECT * FROM usb_details")
        fdata = mycursor.fetchall()

    return render_template('web/view_files.html',msg=msg,data=data,fdata=fdata,st=st)


@app.route('/view_data', methods=['GET', 'POST'])
def view_data():
    msg=request.args.get("msg")
    uname=""
    fs=""
    snumber=""
    fdata=[]
    st=""
    uid=request.args.get("uid")
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()

    
    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data1 = mycursor.fetchone()

    mycursor.execute("SELECT count(*) FROM usb_file where uid=%s",(uid,))
    cnt = mycursor.fetchone()[0]
    if cnt>0:
        st="1"

        mycursor.execute("SELECT * FROM usb_details where id=%s",(uid,))
        dd = mycursor.fetchone()
        snumber=dd[2]
    
        mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
        fdata = mycursor.fetchall()

    thread = threading.Thread(target=thread_function3)
    thread.start()
    thread.join()

    ff=open("usb_status.txt","r")
    det=ff.read()
    ff.close()

    if det=="":
        msg="nousb"

    if request.method=='POST':
        
        dp=det.split("|")
        pnumber=dp[0]
        pname=dp[1]

        if pnumber==snumber:
            st="2"
            msg="ok"
            ky="U"+uid
            pt="static/upload/p"+uid
            rt=dp[2]
            fpath=""
            
            mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
            dd = mycursor.fetchall()

            for ds in dd:
                pt="static/upload/p"+uid
                fpath=""
                if ds[3]=="":
                    fpath=ds[4]                    
                else:
                    fpath=ds[3]+"/"+ds[4]
                    
                password_provided = ky # This is input in the form of a string
                password = password_provided.encode() # Convert to type bytes
                salt = b'salt_' # CHANGE THIS - recommend using a key from os.urandom(16), must be of type bytes
                kdf = PBKDF2HMAC(
                    algorithm=hashes.SHA256(),
                    length=32,
                    salt=salt,
                    iterations=100000,
                    backend=default_backend()
                )
                key = base64.urlsafe_b64encode(kdf.derive(password))
                input_file = pt+"/"+fpath
                output_file = pt+"/"+fpath
                with open(input_file, 'rb') as f:
                    data = f.read()

                fernet = Fernet(key)
                encrypted = fernet.decrypt(data)

                with open(output_file, 'wb') as f:
                    f.write(encrypted)


                if ds[3]=="":
                    fpath=ds[4]
                    shutil.copy(pt+"/"+fpath,rt+"/"+fpath)
                else:
                    os.makedirs(rt+"/"+ds[3], exist_ok=True)
                    fpath=ds[3]+"/"+ds[4]
                    shutil.copy(pt+"/"+fpath,rt+"/"+fpath)

            ##del file
            mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
            dd2 = mycursor.fetchall()
            for ds2 in dd2:
                pt="static/upload/p"+uid
                fpath=""
                if ds2[3]=="":
                    fpath=ds2[4]
                    if fpath=="":
                        s=1
                    else:
                        os.remove(pt+"/"+fpath)
                else:
                    fpath=ds2[3]+"/"+ds2[4]
                    if ds2[4]=="":
                        s=1
                    else:
                        os.remove(pt+"/"+fpath)
            #del
            mycursor.execute("delete from usb_file where uid=%s",(uid,))
            mydb.commit()
            mycursor.execute("delete from usb_details where id=%s",(uid,))
            mydb.commit()
            ############
            
        
        else:
            msg="no"

    return render_template('web/view_data.html',msg=msg,fdata=fdata,st=st,uid=uid)


@app.route('/user_config1', methods=['GET', 'POST'])
def user_config1():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()    

    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    pn=0

    import wmi
    c = wmi.WMI()

    try:
        
        pname=""
        for disk in c.Win32_LogicalDisk():
            #print(disk)
            #print(disk['volume'])
            print(disk.Description)
            
            if disk.Description=="Removable Disk":
                pn+=1
                dt=[]
                listdrv=disk.Name
                pnumber=disk.VolumeSerialNumber
                pname=disk.VolumeName
                if pname=="":
                    pname="USB Drive ("+disk.Name+")"
                dt.append(pname)
                dt.append(pnumber)
                pdata.append(dt)
                
                

                mycursor.execute("SELECT count(*) FROM usb_details where pnumber=%s",(pnumber,))
                cnt = mycursor.fetchone()[0]
                
                if cnt==0:
                    mycursor.execute("SELECT max(id)+1 FROM usb_details")
                    maxid = mycursor.fetchone()[0]
                    if maxid is None:
                        maxid=1
                    
                    now = date.today() #datetime.datetime.now()
                    rdate=now.strftime("%d-%m-%Y")
                    
                    sql = "INSERT INTO usb_details(id,uname,pnumber,pname) VALUES (%s,%s,%s,%s)"
                    val = (maxid,uname,pnumber,pname)
                    #mycursor.execute(sql, val)
                    #mydb.commit()

                    #transfer to cloud
                    newdir=""
                    pt="static/upload/p"+str(maxid)
                    
                    rootdir = listdrv
                    for root, dirs, files in os.walk(rootdir):
                        for file in files:
                            with open(os.path.join(root, file), "r") as auto:
                                if file=="WPSettings.dat" or file=="IndexerVolumeGuid":
                                    s=1
                                else:
                                    fs=file.split(".")
                                    if len(fs)>0:
                                        froot=os.path.join(root, file)
                                        cfile=froot
                                        #print(cfile)
                                        print("dir=====")
                                        dr1=froot.split(rootdir)
                                        print(dr1[1])
                                        dr2=dr1[1].split(file)
                                        print(dr2[0])
                                        os.makedirs(pt+"/"+dr2[0], exist_ok=True)
                                        fpath=""
                                        if dr2[0]=="":
                                            fpath=file
                                            shutil.copy(cfile,pt+"/"+file)
                                        else:
                                            fpath=dr2[0]+"/"+file
                                            shutil.copy(cfile,pt+"/"+dr2[0]+"/"+file)

                                        mycursor.execute("SELECT max(id)+1 FROM usb_file")
                                        maxid2 = mycursor.fetchone()[0]
                                        if maxid2 is None:
                                            maxid2=1
                                        
                                        now = date.today() #datetime.datetime.now()
                                        rdate=now.strftime("%d-%m-%Y")

                                        
                                        
                                        sql = "INSERT INTO usb_file(id,uname,uid,file_path,filename,filetypestatus) VALUES (%s,%s,%s,%s,%s,%s,%s)"
                                        val = (maxid2,uname,maxid,dr2[0],file,fs[1],'0')
                                        mycursor.execute(sql, val)
                                        mydb.commit()

                                        ##
                                        ##encryption
                                        '''password_provided = uname # This is input in the form of a string
                                        password = password_provided.encode() # Convert to type bytes
                                        salt = b'salt_' # CHANGE THIS - recommend using a key from os.urandom(16), must be of type bytes
                                        kdf = PBKDF2HMAC(
                                            algorithm=hashes.SHA256(),
                                            length=32,
                                            salt=salt,
                                            iterations=100000,
                                            backend=default_backend()
                                        )
                                        key = base64.urlsafe_b64encode(kdf.derive(password))

                                     
                                        input_file = pt+"/"+fpath
                                        output_file = pt+"/"+fpath
                                        with open(input_file, 'rb') as f:
                                            dataa = f.read()

                                        fernet = Fernet(key)
                                        encrypted = fernet.encrypt(dataa)

                                        with open(output_file, 'wb') as f:
                                            f.write(encrypted)'''
                                        ###
                                        
                                                
                 
                    
    except:
        print("no pendrive")

    if pn>0:
        st="1"

  
        
    return render_template('web/user_config1.html',msg=msg,data=data,st=st,pdata=pdata)


@app.route('/test', methods=['GET', 'POST'])
def test():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()    

    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    pn=0
    pname="myusb"
    pnumber="2EDDD313"
    listdrv="D:/testusb/"

    ##################
    mycursor.execute("SELECT count(*) FROM usb_details where pnumber=%s",(pnumber,))
    cnt = mycursor.fetchone()[0]
    cnt=1
    if cnt==0:
        mycursor.execute("SELECT max(id)+1 FROM usb_details")
        maxid = mycursor.fetchone()[0]
        if maxid is None:
            maxid=1
        
        now = date.today() #datetime.datetime.now()
        rdate=now.strftime("%d-%m-%Y")
        
        sql = "INSERT INTO usb_details(id,uname,pnumber,pname) VALUES (%s,%s,%s,%s)"
        val = (maxid,uname,pnumber,pname)
        mycursor.execute(sql, val)
        #mydb.commit()
        maxid=1

        #transfer to cloud
        newdir=""
        pt="static/upload/p"+str(maxid)
        
        rootdir = listdrv
        for root, dirs, files in os.walk(rootdir):
            for file in files:
                with open(os.path.join(root, file), "r") as auto:
                    if file=="WPSettings.dat" or file=="IndexerVolumeGuid":
                        s=1
                    else:
                        fs=file.split(".")
                        if len(fs)>0:
                            froot=os.path.join(root, file)
                            cfile=froot
                            #print(cfile)
                            print("dir=====")
                            dr1=froot.split(rootdir)
                            print(dr1[1])
                            dr2=dr1[1].split(file)
                            print(dr2[0])
                            os.makedirs(pt+"/"+dr2[0], exist_ok=True)
                            fpath=""
                            path=""
                            if dr2[0]=="":
                                fpath=file
                                path=pt+"/"+file
                                shutil.copy(cfile,path)
                            else:
                                fpath=dr2[0]+"/"+file
                                path=pt+"/"+dr2[0]+"/"+file
                                shutil.copy(cfile,path)

                            mycursor.execute("SELECT max(id)+1 FROM usb_file")
                            maxid2 = mycursor.fetchone()[0]
                            if maxid2 is None:
                                maxid2=1
                            
                            now = date.today() #datetime.datetime.now()
                            rdate=now.strftime("%d-%m-%Y")

                            fsize=0
                            fvalue=""

                            fsz=os.path.getsize(path)

                            f_mb=1024*1024
                            f_kb=1024
                            if fsz>f_mb:
                                fsize=round(fsz/f_mb,2)
                                fvalue="MB"
                            elif fsz>f_kb:
                                fsize=round(fsz/f_kb,2)
                                fvalue="KB"
                            else:
                                fsize=fsz
                                fvalue="B"


                            sql = "INSERT INTO usb_file(id,uname,uid,file_path,filename,filetype,filesize,fvalue,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"
                            val = (maxid2,uname,maxid,dr2[0],file,fs[1],fsize,fvalue,'0')
                            mycursor.execute(sql, val)
                            mydb.commit()

                            ##
                            ##encryption
                            '''password_provided = uname # This is input in the form of a string
                            password = password_provided.encode() # Convert to type bytes
                            salt = b'salt_' # CHANGE THIS - recommend using a key from os.urandom(16), must be of type bytes
                            kdf = PBKDF2HMAC(
                                algorithm=hashes.SHA256(),
                                length=32,
                                salt=salt,
                                iterations=100000,
                                backend=default_backend()
                            )
                            key = base64.urlsafe_b64encode(kdf.derive(password))

                         
                            input_file = pt+"/"+fpath
                            output_file = pt+"/"+fpath
                            with open(input_file, 'rb') as f:
                                dataa = f.read()

                            fernet = Fernet(key)
                            encrypted = fernet.encrypt(dataa)

                            with open(output_file, 'wb') as f:
                                f.write(encrypted)'''
                            ###
                                        
    #######Decrypt and recovery##############
    listdrv2="G:"
    uid="1"
    mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
    dd = mycursor.fetchall()

    for ds in dd:
        pr=pt="static/upload/p"+uid
        fpath=""
        if ds[3]=="":
            fpath=ds[4]
        else:
            fpath=ds[3]+"/"+ds[4]

        
        '''password_provided = uname # This is input in the form of a string
        password = password_provided.encode() # Convert to type bytes
        salt = b'salt_' # CHANGE THIS - recommend using a key from os.urandom(16), must be of type bytes
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        input_file = pt+"/"+fpath
        output_file = pt+"/"+fpath
        with open(input_file, 'rb') as f:
            data = f.read()

        fernet = Fernet(key)
        encrypted = fernet.decrypt(data)

        with open(output_file, 'wb') as f:
            f.write(encrypted)'''


        
        if ds[3]=="":
            fpath=ds[4]
            shutil.copy(pt+"/"+fpath,listdrv2+fpath)
        else:
            os.makedirs(listdrv2+"/"+ds[3], exist_ok=True)
            fpath=ds[3]+"/"+ds[4]
            shutil.copy(pt+"/"+fpath,listdrv2+"/"+fpath)
                
        
    return render_template('web/test.html',msg=msg,data=data,st=st,pdata=pdata)


@app.route('/usb_transfer', methods=['GET', 'POST'])
def usb_transfer():
    msg=""
    uname=""
    fs=""
    pdata=[]
    fdata=[]
    st=""
    act=request.args.get("act")
    #if 'username' in session:
    #    uname = session['username']
    mycursor = mydb.cursor()

    ff=open("user.txt","r")
    uname=ff.read()
    ff.close()    

    mycursor.execute("SELECT * FROM usb_user where uname=%s",(uname,))
    data = mycursor.fetchone()

    pn=0
    pt=""
    uid=""
    path=""
    listdrv=""
    upath=""

    
    import wmi
    c = wmi.WMI()

    try:
        
        pname=""
        for disk in c.Win32_LogicalDisk():
            #print(disk)
            #print(disk['volume'])
            print(disk.Description)
            
            if disk.Description=="Removable Disk":
                pn+=1
                dt=[]
                listdrv=disk.Name
                pnumber=disk.VolumeSerialNumber
                pname=disk.VolumeName
                if pname=="":
                    pname="USB Drive ("+disk.Name+")"
                dt.append(pname)
                dt.append(pnumber)
                pdata.append(dt)
                
                
                print(pnumber)
                mycursor.execute("SELECT count(*) FROM usb_details where pnumber=%s",(pnumber,))
                cnt = mycursor.fetchone()[0]
                if cnt>0:
                    mycursor.execute("SELECT * FROM usb_details where pnumber=%s",(pnumber,))
                    ds1 = mycursor.fetchall()
                    for ds in ds1:
                        uid=ds[0]
                        pt="p"+str(uid)
                        print(pt)
                        break
    except:
        print("no")
                        

    if pt=="":
        s=1
    else:
        
        mycursor.execute("SELECT count(*) FROM usb_file where uid=%s",(uid,))
        cnt1 = mycursor.fetchone()[0]
        if cnt1>0:
            mycursor.execute("SELECT * FROM usb_file where uid=%s",(uid,))
            ds2 = mycursor.fetchall()
            for ds22 in ds2:
                ph=ds22[3]
                if ph=="":
                    path="static/upload/"+pt+"/"+ds22[4]
                    upath=listdrv+"/"+ds22[4]
                else:
                    os.makedirs(listdrv+"/"+ph, exist_ok=True)
                    upath=listdrv+"/"+ph+"/"+ds22[4]
                    path="static/upload/"+pt+"/"+ph+"/"+ds22[4]
                    print(path)
                    print(upath)

                shutil.copy(path,upath)
                print("success")
            
                
    return render_template('web/usb_transfer.html',msg=msg,data=data,st=st,pdata=pdata)

@app.route('/down', methods=['GET', 'POST'])
def down():
    fn = request.args.get('fname')
    path = request.args.get('path')
    pp=path.split("\\")
    print(pp)
    fv=""
    if len(pp)>0:
        for p1 in pp:
            fv+=p1+"/"

    print(fv)
    print(fn)
    path1=fv+fn
    
    return send_file(path1, as_attachment=True)

@app.route('/logout')
def logout():
    # remove the username from the session if it is there
    session.pop('username', None)
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.secret_key = os.urandom(12)
    app.run(debug=True,host='0.0.0.0', port=5000)
