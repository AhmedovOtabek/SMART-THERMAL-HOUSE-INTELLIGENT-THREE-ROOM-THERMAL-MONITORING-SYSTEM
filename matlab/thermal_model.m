% Smart Thermal House: statsionar va dinamik uch xona issiqlik modeli
clear; clc;
K12=35; K23=25; Kie=[50;40;30]; Q=[1200;800;600]; Te=-10; % tashqi harorat, C
A=[K12+Kie(1),-K12,0; -K12,K12+K23+Kie(2),-K23; 0,-K23,K23+Kie(3)];
B=Q+Kie*Te;
Tss=A\B;
fprintf('Statsionar haroratlar (C): %.3f, %.3f, %.3f\n',Tss);
fprintf('Qoldiq norma ||A*T-B||_2 = %.3e W\n',norm(A*Tss-B,2));
% Har bir tugundagi statsionar balans qoldig'i (W)
flow=[Q(1)+Kie(1)*(Te-Tss(1))+K12*(Tss(2)-Tss(1)); ...
      Q(2)+Kie(2)*(Te-Tss(2))+K12*(Tss(1)-Tss(2))+K23*(Tss(3)-Tss(2)); ...
      Q(3)+Kie(3)*(Te-Tss(3))+K23*(Tss(2)-Tss(3))];
fprintf('Tugun issiqlik balans qoldiqlari (W): %.3e, %.3e, %.3e\n',flow);
% Dinamik model: C_i*dT_i/dt = issiqlik oqimlari + Q_i. C_i J/K.
C=[2.0e6;1.8e6;1.6e6]; T0=[18;18;18]; tspan=[0 24*3600];
[t,T]=ode45(@(t,T) thermal_rhs(t,T,C,Q,K12,K23,Kie),tspan,T0);
figure('Name','Xonalar dinamik harorati'); plot(t/3600,T,'LineWidth',1.5); grid on;
xlabel('Vaqt (soat)'); ylabel('Harorat (°C)'); legend('1-xona','2-xona','3-xona','Location','best');
title('Dinamik issiqlik modeli');
figure('Name','Statsionar model'); bar(1:3,[Tss,T(end,:)']); grid on; xlabel('Xona'); ylabel('Harorat (°C)'); legend('Statsionar','Dinamik yakun');
% O'lchov bilan taqqoslash: sensor qiymatlarini CSV faylidan kiriting.
sensor=[NaN;NaN;NaN]; if all(isfinite(sensor)), disp(table((1:3)',Tss,sensor,Tss-sensor,'VariableNames',{'Xona','Model_C','Sensor_C','Farq_C'})); end
function dT=thermal_rhs(t,T,C,Q,K12,K23,Kie)
Te=-10+5*sin(2*pi*t/(24*3600)); % misol: bir sutkalik tashqi harorat sikli
q12=K12*(T(2)-T(1)); q23=K23*(T(3)-T(2));
dT=[Q(1)+Kie(1)*(Te-T(1))+q12; Q(2)+Kie(2)*(Te-T(2))-q12+q23; Q(3)+Kie(3)*(Te-T(3))-q23]./C;
end
